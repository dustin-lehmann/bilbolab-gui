# SliderWidget

![SliderWidget](../images/widgets/SliderWidget.gif)

A flat fill-bar slider: the whole tile is the track and the fill shows the value. It sends the chosen number to Python on release, or continuously while dragging.

Category: [Inputs](../Widget-Reference.md#inputs)  
Import: `from bilbolab_gui.widgets import SliderWidget`

## Example

```python
from bilbolab_gui.widgets import SliderWidget

speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, increment=1, value=40,
                     continuousUpdates=True)
page.add(speed, row=1, column=1, width=12, height=2)
speed.callbacks.value_changed.register(lambda value, *args, **kwargs: robot.set_speed(value / 100))
speed.value = 60          # from Python
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id; also the default title. |
| `min_value` | Lowest value (default 0), rounded to the increment. |
| `max_value` | Highest value (default 10), rounded to the increment. |
| `increment` | Step size (default 1). It must be > 0 and sets the number of shown decimals; an integer step shows integers. |
| `value` | Initial value (default 0), rounded and clamped. |
| `config` | Optional dict of options, merged with **kwargs (kwargs win). |
| `**kwargs` | Options from SliderWidgetConfig. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `automaticReset` | — | Value the slider jumps back to after release (null = no reset). After the final value it sends this value too, so Python sees both. |
| `color` | `[0.7, 0.7, 0.7]` | Background color of the tile. CSS string or RGB(A) list 0-1 (Python default [0.7, 0.7, 0.7]). |
| `continuousUpdates` | `False` | true sends the value while dragging, throttled to maxContinuousUpdatesPerSecond, and shows a 🔄 icon; false sends only on release and plays an 'accepted' flash. |
| `direction` | `'horizontal'` | 'horizontal' \| 'vertical' (vertical fills from the bottom). |
| `increment` | `1` (browser) | Set internally from the constructor's increment. The step the value snaps to. |
| `maxContinuousUpdatesPerSecond` | `20` (browser) | Maximum rate of continuous updates in Hz (default 20). A trailing update sends the last value. Read once when the widget is built. |
| `max_value` | `10` (browser) | Set internally from the constructor's max_value. Upper end of the track. |
| `min_value` | `0` (browser) | Set internally from the constructor's min_value. Lower end of the track. |
| `snapToTicks` | `False` | true makes dragging snap to the nearest value in ticks instead of to the increment (only if ticks is non-empty). |
| `text_color` | `[1, 1, 1]` | Color of the title and value text. CSS string or RGB(A) list 0-1. |
| `ticks` | — | List of values drawn as tick lines on the track. Python rounds them to the increment; it raises ValueError if this is not a list. |
| `title` | `''` (browser) | Title text in the tile (default: the widget id). Inserted as HTML. |
| `value` | `0` (browser) | Set internally. The current value, sent from Python's value property. |
| `visible` | `True` (browser) | false hides the slider. |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `automaticResetValue` | — | No effect found in the code. The JS reads automaticReset; this Python-only name is sent but ignored. |
| `fontSize` | `12` | No effect found in the code (Python-only option, default 12; the JS does not read it). |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `click` | Never. No code calls it. | None (never called). |
| `value_changed` | Whenever value is set: by a slider_change event from the browser (on release, while dragging with continuousUpdates, and again for automaticReset), or by Python code, including the constructor. | One positional argument: the new value, rounded to the increment and clamped (float or int). |

## Methods and properties

| | |
|---|---|
| `value (property, settable)` | Current value. Setting it rounds and clamps, sends it to the browser and fires value_changed. |
| `min_value / max_value / increment (attributes)` | Range and step. Change them with updateConfig(min_value=...), which sets the attribute and resends the configuration. |

## Good to know

- Use automaticReset, not automaticResetValue. Only the former reaches the JS.
- value_changed fires on every set, including when Python sets the value itself, so guard against feedback loops.
- direction and maxContinuousUpdatesPerSecond are read once when the drag listeners are attached. Changing them later via updateConfig does not change the drag behaviour.

---
Source: `bilbolab_gui/lib/objects/python/sliders.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
