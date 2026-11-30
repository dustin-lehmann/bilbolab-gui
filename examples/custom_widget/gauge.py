"""The Python half of the gauge widget. The JavaScript half is frontend/gauge.js."""
import dataclasses
from typing import Any

from bilbolab_gui.widgets import Widget, WidgetConfig, Widget_Callbacks, callback_definition, CallbackContainer


@dataclasses.dataclass
class GaugeConfig(WidgetConfig):
    """The options of the widget. They are sent to the browser as they are (see Gauge.getConfiguration)."""
    title: str = ''
    min_value: float = 0
    max_value: float = 100
    unit: str = ''
    color: Any = dataclasses.field(default_factory=lambda: [0.3, 0.65, 0.95])


@callback_definition
class GaugeCallbacks(Widget_Callbacks):
    clicked: CallbackContainer          # clicked(value): the person clicked on the gauge


class Gauge(Widget):
    type = 'example_gauge'              # the name the JavaScript class is registered under (registerWidget)

    def __init__(self, widget_id: str | None = None, value: float = 0, **kwargs):
        super().__init__(widget_id, **kwargs)
        self.config = GaugeConfig.from_kwargs(kwargs, owner=self)
        self.callbacks = GaugeCallbacks()
        self._value = value

    @property
    def value(self) -> float:
        return self._value

    @value.setter
    def value(self, value: float):
        self._value = value
        self.sendUpdate({'value': value})          # arrives in update(data) of the JavaScript class

    def getConfiguration(self) -> dict:
        """What the JavaScript class gets as its configuration when it is built."""
        return {**self.config, 'value': self._value}

    def handleEvent(self, message, sender=None):
        """Events the JavaScript class sends with this.callbacks.get('event').call({...})."""
        if message.get('event') == 'gauge_click':
            self.callbacks.clicked.call(self._value)
