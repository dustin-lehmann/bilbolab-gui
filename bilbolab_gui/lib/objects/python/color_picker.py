"""
ColorPickerWidget: pick a colour with a hue/saturation wheel, a saturation/value box or RGB/HSV sliders, a hex
field and optional preset swatches. The browser side (lib/objects/js/color_picker.js) is built on iro.js.

Colours are lists of three floats from 0 to 1, as everywhere else in the GUI.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Optional

from bilbolab_gui.lib.objects.config import WidgetConfig
from bilbolab_gui.lib.objects.objects import Widget, Widget_Callbacks
from bilbolab_gui.utils.callbacks import callback_definition, CallbackContainer

COLOR_PICKER_MODES = ('wheel', 'box', 'sliders')


# ======================================================================================================================
@callback_definition
class ColorPickerWidgetCallbacks(Widget_Callbacks):
    value_changed: CallbackContainer


@dataclasses.dataclass
class ColorPickerWidgetConfig(WidgetConfig):
    title: Any = None
    swatches: Any = None  # list of [r, g, b] preset colours, shown as a row of buttons
    max_updates_per_second: float = 10  # rate limit of value_changed while the user drags
    mode: str = 'wheel'  # mode shown first: 'wheel' | 'box' | 'sliders'
    modes: Any = dataclasses.field(default_factory=lambda: list(COLOR_PICKER_MODES))  # modes offered, in this order


class ColorPickerWidget(Widget):
    """
        picker = ColorPickerWidget('led_color', value=[1.0, 0.5, 0.0], title='Colour',
                                   swatches=[[1, 0, 0], [0, 1, 0], [0, 0, 1]], max_updates_per_second=10)
        picker.callbacks.value_changed.register(lambda value: print(value))   # value = [r, g, b], 0..1
        picker.value = [0.2, 0.4, 1.0]   # updates the browser, does not call value_changed
    """
    type = 'color_picker'
    callbacks: ColorPickerWidgetCallbacks
    config: ColorPickerWidgetConfig

    # === INIT =========================================================================================================
    def __init__(self, widget_id: str | None = None, value=None, config: Optional[dict] = None, **kwargs):
        super().__init__(widget_id)

        self.config = ColorPickerWidgetConfig.from_kwargs({**(config or {}), **kwargs}, owner=self)
        self.callbacks = ColorPickerWidgetCallbacks()

        if self.config['title'] is None:
            self.config['title'] = self.id

        if self.config['swatches'] is not None:
            self.config['swatches'] = [self._parseColor(swatch) for swatch in self.config['swatches']]

        modes = [mode for mode in (self.config['modes'] or COLOR_PICKER_MODES) if mode in COLOR_PICKER_MODES]
        if not modes:
            raise ValueError(f"modes must contain at least one of {COLOR_PICKER_MODES}")
        self.config['modes'] = modes
        if self.config['mode'] not in modes:
            self.config['mode'] = modes[0]

        if float(self.config['max_updates_per_second']) <= 0:
            raise ValueError('max_updates_per_second must be greater than 0')

        self._value = self._parseColor([1.0, 1.0, 1.0] if value is None else value)

    # === PROPERTIES ===================================================================================================
    @property
    def value(self) -> list[float]:
        return list(self._value)

    @value.setter
    def value(self, value):
        """Set the colour from Python. Updates the browser; value_changed is not called."""
        self._value = self._parseColor(value)
        self.function('setValue', list(self._value), spread_args=False)

    # === METHODS ======================================================================================================
    def getConfiguration(self) -> dict:
        return {
            'value': list(self._value),
            **self.config,
        }

    # ------------------------------------------------------------------------------------------------------------------
    def handleEvent(self, message, sender=None) -> None:
        if 'event' not in message:
            self.logger.warning(f"Got unknown message: {message}")
            return

        match message['event']:
            case 'color_change':
                try:
                    value = self._parseColor(message['data']['value'])
                except (KeyError, TypeError, ValueError):
                    self.logger.warning(f"Got invalid colour: {message.get('data')}")
                    return
                # not sent back: the browser already shows it, and an echo would fight with an ongoing drag
                self._value = value
                self.callbacks.value_changed.call(list(value))
            case _:
                self.logger.warning(f"Got unknown message: {message}")

    # === PRIVATE METHODS ==============================================================================================
    @staticmethod
    def _parseColor(color) -> list[float]:
        """[r, g, b] (or longer, the rest is ignored) with values from 0 to 1, clamped."""
        if isinstance(color, (str, bytes)) or not hasattr(color, '__len__') or len(color) < 3:
            raise ValueError(f"A colour must be a list [r, g, b] of floats from 0 to 1, got {color!r}")
        return [min(1.0, max(0.0, float(channel))) for channel in list(color)[:3]]
