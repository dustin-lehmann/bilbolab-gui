"""
Scope: a live plot whose data the user picks in the browser.

The application registers named sources (a getter each); in the GUI a panel lists them, grouped and searchable,
and the user ticks what to plot, sets the y range per unit and the time window. Sources with the same unit share a
y axis (first unit left, second right, ...). Only selected sources are sampled, at ``rate`` Hz.

    scope = ScopeWidget('scope', title='Scope', default=['Barometer/Height'])
    scope.add_source('baro_h', lambda: drone.baro_height, name='Height', group='Barometer', unit='m')

The selection is shared by all browsers (like any widget state); each browser also keeps it in localStorage and
restores it when the application starts again with the default selection.
"""
from __future__ import annotations

import dataclasses
import math
import threading
import time
from typing import Any, Callable

from bilbolab_gui.lib.plot.realtime.rt_plot import RT_Plot_Widget, TimeSeries

# Line colours, picked in order for newly selected sources (a source keeps its colour while the app runs)
PALETTE = [
    [0.36, 0.62, 1.0], [0.98, 0.62, 0.25], [0.4, 0.82, 0.5], [0.93, 0.38, 0.45], [0.72, 0.55, 0.95],
    [0.3, 0.85, 0.9], [0.95, 0.85, 0.35], [0.9, 0.5, 0.8], [0.6, 0.75, 0.45], [0.75, 0.75, 0.8],
]
WINDOWS = [5, 10, 30, 60, 120]  # s, offered in the panel
VALUES_RATE = 2.0  # Hz: live values in the open panel


@dataclasses.dataclass
class ScopeSource:
    id: str
    getter: Callable[[], Any]  # returns a number, or None when there is no data
    name: str = ''
    group: str = ''
    unit: str = ''
    precision: int = 2
    description: str = ''
    color: list | None = None
    label: str = ''  # legend text (default: name)

    def read(self) -> float | None:
        try:
            value = self.getter()
        except Exception:
            return None
        try:
            value = float(value)
        except (TypeError, ValueError):
            return None
        return value if math.isfinite(value) else None

    def info(self) -> dict:
        return {'id': self.id, 'name': self.name or self.id, 'label': self.label or self.name or self.id,
                'group': self.group, 'unit': self.unit,
                'precision': self.precision, 'description': self.description}


class _SourceSeries(TimeSeries):
    """A plot line that reads its source on every sample (RT_Plot_Backend calls get_data at its rate)."""
    source: ScopeSource = None

    def get_data(self):
        return self.source.read()


class ScopeWidget(RT_Plot_Widget):
    type = 'scope'

    def __init__(self, widget_id: str | None = None, title: str = 'Scope', window: float = 10, rate: float = 20,
                 default: list[str] | None = None, plot_config: dict | None = None, **kwargs):
        """
        Args:
            title: plot title
            window: initial time window [s]
            rate: samples per second of the selected sources
            default: source ids selected at start (and after "Reset" in the panel)
        """
        config = {'title': title, 'x_axis_config': {'window_time': window}, 'show_legend': True,
                  'legend_position': 'bottom', 'Ts': 1.0 / rate, 'layout_padding': {'top': 14, 'left': 4},
                  **(plot_config or {})}
        super().__init__(widget_id, plot_config=config, **kwargs)
        self.sources: dict[str, ScopeSource] = {}
        self.default = list(default or [])
        self.selected: list[str] = []
        self.ranges: dict[str, dict] = {}  # unit -> {'min': x|None, 'max': x|None}
        self.window = window
        self.modified = False  # the user changed the selection since the start
        self._colors: dict[str, list] = {}
        self._lock = threading.RLock()
        self._panels_open = 0
        self._exit = False
        self._values_thread = threading.Thread(target=self._values_task, daemon=True)
        self._values_thread.start()

    # === SOURCES ======================================================================================================
    def add_source(self, id: str, getter: Callable[[], Any], name: str = '', group: str = '', unit: str = '',
                   precision: int = 2, description: str = '', color=None, label: str = '') -> ScopeSource:
        """Register a source. ``getter`` returns a number or None (no data: a gap in the line).
        name: shown in the panel (under its group); label: legend text (default: name)."""
        source = ScopeSource(id, getter, name, group, unit, precision, description, color, label)
        with self._lock:
            self.sources[id] = source
            if id in self.default and id not in self.selected and not self.modified:
                self._select(self.selected + [id])
        self._send_sources()
        return source

    def add_sources(self, sources: list[dict]) -> None:
        """Several sources at once (one message to the browsers): dicts with the arguments of add_source."""
        with self._lock:
            for kwargs in sources:
                source = ScopeSource(**kwargs)
                self.sources[source.id] = source
                if source.id in self.default and source.id not in self.selected and not self.modified:
                    self._select(self.selected + [source.id])
        self._send_sources()

    def remove_source(self, id: str):
        with self._lock:
            if id not in self.sources:
                return
            if id in self.selected:
                self._select([s for s in self.selected if s != id])
            del self.sources[id]
        self._send_sources()

    def select(self, ids: list[str]):
        """Set the plotted sources from code (unknown ids are ignored)."""
        with self._lock:
            self._select(ids)
        self._send_state()

    def set_range(self, unit: str, min: float | None = None, max: float | None = None):
        """Fixed y range for all sources with this unit; None/None: automatic."""
        with self._lock:
            self._set_range(unit, min, max)
        self._send_state()

    # === STATE ========================================================================================================
    def state(self) -> dict:
        with self._lock:
            return {'selected': list(self.selected), 'ranges': dict(self.ranges), 'window': self.window,
                    'modified': self.modified, 'default': list(self.default), 'windows': WINDOWS,
                    'units': self._units(),
                    'colors': {sid: self._colors.get(sid) or self.sources[sid].color for sid in self.selected}}

    def getPayload(self) -> dict:
        payload = super().getPayload()
        with self._lock:
            payload['scope'] = {'sources': [s.info() for s in self.sources.values()], 'state': self.state()}
        return payload

    # === EVENTS =======================================================================================================
    def handleEvent(self, message, sender=None) -> None:
        event = message.get('event')
        data = message.get('data') or {}
        with self._lock:
            match event:
                case 'scope_select':
                    self.modified = True
                    self._select(list(data.get('selected', [])))
                case 'scope_toggle':
                    self.modified = True
                    sid = data.get('id')
                    if sid in self.selected:
                        self._select([s for s in self.selected if s != sid])
                    else:
                        self._select(self.selected + [sid])
                case 'scope_range':
                    self.modified = True
                    self._set_range(str(data.get('unit', '')), data.get('min'), data.get('max'))
                case 'scope_window':
                    self.modified = True
                    self._set_window(float(data.get('window', self.window)))
                case 'scope_reset':
                    self.modified = False
                    self.ranges.clear()
                    self._select(list(self.default))
                case 'scope_restore':
                    # a browser's saved selection, applied only while nobody changed the selection in this run
                    if self.modified:
                        pass
                    else:
                        saved = data.get('state') or {}
                        self.modified = True
                        for unit, r in (saved.get('ranges') or {}).items():
                            self._set_range(unit, r.get('min'), r.get('max'))
                        if saved.get('window'):
                            self._set_window(float(saved['window']))
                        self._select(list(saved.get('selected', [])))
                case 'scope_panel':
                    self._panels_open = max(0, self._panels_open + (1 if data.get('open') else -1))
                    if data.get('open'):
                        self._send_values()
                    return
                case _:
                    return
        self._send_state()

    def onDelete(self):
        self._exit = True
        super().onDelete()

    # === PRIVATE ======================================================================================================
    def _units(self) -> list[str]:
        units = []
        for sid in self.selected:
            unit = self.sources[sid].unit if sid in self.sources else ''
            if unit not in units:
                units.append(unit)
        return units

    @staticmethod
    def _axis_id(unit: str) -> str:
        return 'u_' + (unit or 'none')

    def _select(self, ids: list[str]):
        ids = [i for i in dict.fromkeys(ids) if i in self.sources]
        plot = self.plot
        # remove lines no longer wanted
        for sid in [s for s in self.selected if s not in ids]:
            plot.remove_timeseries(sid)
        self.selected = [s for s in self.selected if s in ids]
        # add axes, then lines
        for sid in ids:
            if sid in self.selected:
                continue
            source = self.sources[sid]
            axis_id = self._axis_id(source.unit)
            if axis_id not in plot.y_axes:
                r = self.ranges.get(source.unit, {})
                n = len({self.sources[s].unit for s in self.selected})  # units already shown
                side = 'left' if n % 2 == 0 else 'right'
                plot.add_y_axis(axis_id, config={'label': source.unit or '–', 'side': side,
                                                 'precision': source.precision, 'min': r.get('min'),
                                                 'max': r.get('max'), 'grid': n == 0})  # grid of the first only
            color = source.color or self._colors.get(sid)
            if color is None:
                used = {tuple(c) for k, c in self._colors.items() if k in ids}
                color = next((c for c in PALETTE if tuple(c) not in used), PALETTE[len(self._colors) % len(PALETTE)])
                self._colors[sid] = color
            series = _SourceSeries(sid, axis_id, name=self._label(source), unit=source.unit,
                                   color=list(color[:3]) + [1.0], precision=source.precision, width=1)
            series.source = source
            plot.add_timeseries(series)
            self.selected.append(sid)
        # drop axes without lines
        wanted = {self._axis_id(u) for u in self._units()}
        for axis_id in [a for a in plot.y_axes if a not in wanted]:
            plot.remove_y_axis(axis_id)

    @staticmethod
    def _label(source: ScopeSource) -> str:
        return source.label or source.name or source.id

    def _set_range(self, unit: str, lo, hi):
        lo = None if lo in (None, '') else float(lo)
        hi = None if hi in (None, '') else float(hi)
        if lo is not None and hi is not None and lo >= hi:
            lo, hi = None, None
        if lo is None and hi is None:
            self.ranges.pop(unit, None)
        else:
            self.ranges[unit] = {'min': lo, 'max': hi}
        axis = self.plot.y_axes.get(self._axis_id(unit))
        if axis is not None:
            axis.update(min=lo, max=hi)

    def _set_window(self, window: float):
        self.window = max(1.0, min(600.0, window))
        self.plot.update_x_axis(window_time=self.window)

    def _send_sources(self):
        with self._lock:
            sources = [s.info() for s in self.sources.values()]
        self.function('setSources', [sources], spread_args=True)
        self._send_state()

    def _send_state(self):
        self.function('setState', [self.state()], spread_args=True)

    def _send_values(self):
        with self._lock:
            sources = list(self.sources.values())
        values = {s.id: s.read() for s in sources}
        self.function('setValues', [values], spread_args=True)

    def _values_task(self):
        while not self._exit:
            time.sleep(1.0 / VALUES_RATE)
            if self._panels_open > 0:
                try:
                    self._send_values()
                except Exception:
                    pass
