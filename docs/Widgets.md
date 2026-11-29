# Widgets

An overview by kind. Every widget with all its options, defaults, callbacks, methods and an animation is in the
**[Widget reference](Widget-Reference.md)**.

Every widget is imported from `bilbolab_gui.widgets`. The showcase has a page per kind where each can be tried:

```bash
python -m examples.showcase.showcase_example      # category "Widgets"
```

Options are given as keyword arguments and can be changed later with `widget.updateConfig(...)`. An option
that the widget does not know is reported with a warning that names the widget, so a typing error does not
pass silently. Every widget accepts `tooltip='...'`, shown after hovering for a moment or on a right-click.

![Buttons](images/widgets-buttons.jpg)

## Buttons

| Widget | Use |
|---|---|
| `Button` | `Button(widget_id='start', text='Start', color=[0.15, 0.45, 0.2])`; reports `click`, `doubleClick`, `longClick`, `rightClick` |
| `MultiStateButton` | steps through named states: `MultiStateButton(id='mode', states=['OFF', 'ON'], color=[grey, green], title='Mode')`. You decide what a click does and set the state with `updateConfig(state='ON')` |
| `ConfirmButton` | fires only on a second click within three seconds; for things that should not happen by accident |

A widget can carry a context menu:

```python
from bilbolab_gui.widgets import ContextMenuItem
item = ContextMenuItem(id='reset', name='Reset')
button.context_menu.addItem(item)
item.callbacks.click.register(on_reset)
```

## Inputs

| Widget | Use |
|---|---|
| `SliderWidget` | a bar that fills: `min_value`, `max_value`, `increment`, `value`; `continuousUpdates=True` reports while dragging |
| `ClassicSliderWidget` | the familiar thumb on a track |
| `RotaryDialWidget` | a dial; `increment` makes it snap |
| `MultiSelectWidget` | one of several options: `options={'eco': {'label': 'Eco', 'color': [...]}, ...}` |
| `CheckboxWidget` | on or off |
| `InputWidget` | text or a number: `datatype='float'`, `validator=lambda x: 0 <= x <= 10` rejects other values |
| `JoystickWidget` | a stick that reports `x` and `y` in -1..1 |

Their callbacks: `value_changed` (sliders, dial, input), `selection_changed` (select), `changed` (checkbox),
`position_changed` (joystick).

## Displays

![Displays](images/widgets-displays.jpg)

| Widget | Use |
|---|---|
| `DigitalNumberWidget` | a number in fixed-width digits with a `unit`. Leading zeros are greyed, the decimal point does not move. `color_ranges=[{'min': 80, 'max': 100, 'color': [...]}]` colours it by value |
| `SparklineNumber` | the same with a small trend line behind it |
| `DigitalClockWidget` | a running clock or stopwatch |
| `TextWidget` | plain text |
| `StatusWidget` | a list of named states with a coloured dot each |
| `LineScrollWidget` | lines that scroll, such as an event feed |
| `CircleIndicator`, `LoadingIndicator`, `ProgressIndicator`, `BatteryIndicatorWidget` | a lamp, a spinner, a progress bar, a battery |
| `ConnectionIndicator`, `InternetIndicator`, `NetworkIndicator`, `JoystickIndicator` | signal bars and symbols for a link, internet, network and a gamepad |
| `ImageWidget`, `UpdatableImageWidget` | a picture from a file, or one that Python replaces: `setFromFile`, `setFromArray`, `setFromPIL`, `setFromMatplotLib` |

## Tables

`Table` has typed columns (`TextColumn`, `NumberColumn`, `SliderColumn`, `CheckboxColumn`, `IndicatorColumn`,
`SelectColumn`, `ButtonColumn`) and groups of rows that fold. A change made in the browser arrives as a
request; your program accepts it by writing the value back:

```python
row['armed'].callbacks.update_request.register(lambda value, *a, **kw: row['armed'].set(bool(value)))
```

`ParameterTable` builds a settings form from a dataclass, with limits, units and help text taken from the
field metadata, and an Apply button:

```python
@dataclasses.dataclass
class Settings:
    max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s',
                                                                'help': 'Top speed on a path.'})
    shorten: bool = True

table = ParameterTable('settings', settings, title='Robot', show_title=True)
table.callbacks.applied.register(lambda changes, *a, **kw: print(changes))
```

## Feedback

| Widget | Use |
|---|---|
| `Callout` | a note that slides in: `gui.callout_handler.add(Callout(content='Saved', callout_type=CalloutType.SUCCESS, timeout=3))` |
| `Popup` | a dialog or its own browser window with a grid for widgets: `gui.openPopup(popup)` |
| `LogViewer` | log lines with level filter and search; `add(text, level='warning', source='robot')` |
| `Timeline` | phases and events over time: `start_phase('Driving')`, `end_phase()`, `event('Goal')` |
| `StateMachineWidget` | states and transitions as a graph, the current one highlighted, clicks reported |

## Plots, map and 3D

See [Plots, map and 3D](Plots-Map-and-3D.md).
