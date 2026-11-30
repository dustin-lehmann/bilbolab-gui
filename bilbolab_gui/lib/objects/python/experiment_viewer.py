"""
ExperimentViewerWidget: shows the result of an experiment run (overview, action timeline and table, log,
plots of the recorded samples). Files can be dropped onto it in the browser, or the program sends the data:

    viewer = ExperimentViewerWidget('viewer', presets='plot_presets.yaml')
    viewer.load_data(result_dict, file_name='run_3.json')

Result format (JSON): {id, status, meta: {description, date, robot_id, ...}, definition, samples: [{time, ...}],
action_data: {action_id: {type, status, start_tick, end_tick, ...}}, logs: [...]}. Samples are dicts (nested
fields are plotted by dot path, e.g. 'state.x'); 'time' in seconds, or 'tick' counted in 10 ms.
"""
from __future__ import annotations

import dataclasses
import json
import os

from bilbolab_gui.lib.objects.config import WidgetConfig
from bilbolab_gui.lib.objects.objects import Widget


def load_presets(presets) -> list:
    """
    Normalise the `presets` argument: path of a preset YAML file, YAML text, a list of preset dicts
    ({label, category, description, fields: [...]}) or a list of these. YAML is parsed in the browser.
    """
    if presets is None:
        return []
    if isinstance(presets, (str, os.PathLike)) or isinstance(presets, dict):
        presets = [presets]
    if presets and all(isinstance(p, dict) and 'fields' in p for p in presets):
        return [list(presets)]
    sources = []
    for entry in presets:
        if isinstance(entry, os.PathLike) or (isinstance(entry, str) and '\n' not in entry
                                              and entry.endswith(('.yaml', '.yml'))):
            with open(os.fspath(entry), 'r', encoding='utf-8') as f:
                sources.append(f.read())
        elif isinstance(entry, (str, list, dict)):
            sources.append(entry)
        else:
            raise TypeError(f"Preset source must be a path, YAML text, a dict or a list, not {type(entry).__name__}")
    return sources


@dataclasses.dataclass
class ExperimentViewerWidgetConfig(WidgetConfig):
    dark_mode: bool = True
    transparent: bool = False


class ExperimentViewerWidget(Widget):
    """
    :param presets: plot presets (a preset = a named set of sample fields): path of a YAML file
                    (``presets: [{label, category, fields: [...]}]``), YAML text, a list of preset dicts, or a list
                    of these
    """
    type = 'experiment_viewer'
    config: ExperimentViewerWidgetConfig

    def __init__(self, widget_id: str, presets=None, **kwargs):
        super().__init__(widget_id, **kwargs)
        self.config = ExperimentViewerWidgetConfig.from_kwargs(kwargs, owner=self)
        self._presets = load_presets(presets)
        self._data = None  # last result sent with load_data(), shown in pages opened later as well
        self._file_name = ''

    # ------------------------------------------------------------------------------------------------------------------
    def getConfiguration(self) -> dict:
        config = {**self.config}
        config['presets'] = self._presets
        if self._data is not None:
            config['experiment_data'] = self._data
            config['file_name'] = self._file_name
        return config

    # ------------------------------------------------------------------------------------------------------------------
    def handleEvent(self, message, sender=None) -> None:
        pass  # 'file_loaded' (a file was dropped in the browser) needs no handling

    # ------------------------------------------------------------------------------------------------------------------
    def load_data(self, data: dict, file_name: str = ''):
        """Show an experiment result (dict in the result format)."""
        self._data = data
        self._file_name = file_name
        self.function('loadData', [data, file_name])

    def load_file(self, path: str):
        """Show an experiment result from a JSON file."""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.load_data(data, os.path.basename(path))

    def clear(self):
        self._data = None
        self._file_name = ''
        self.function('clear', [])

    def set_presets(self, presets):
        """Replace the plot presets (same forms as the `presets` argument)."""
        self._presets = load_presets(presets)
        self.function('setPresets', [self._presets])
