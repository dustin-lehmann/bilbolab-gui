# ClassicSliderWidget

![ClassicSliderWidget](../images/widgets/ClassicSliderWidget.gif)

A conventional slider with a stem, a fill and a draggable handle, plus a title and a value label. It sends the chosen number to Python on release, or continuously while dragging.

Category: [Inputs](../Widget-Reference.md#inputs)  
Import: `from bilbolab_gui.widgets import ClassicSliderWidget`

## Example

```python
from bilbolab_gui.widgets import ClassicSliderWidget

gain = ClassicSliderWidget(widget_id='gain', title='Gain:', title_position='left', valuePosition='right',
                           min_value=0, max_value=100, increment=5, value=30)
page.add(gain, row=1, column=1, width=12, height=1)
gain.callbacks.value_changed.register(lambda value, *args, **kwargs: print(value))
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id; also the default title. |
| `min_value` | Lowest value (default 0), rounded to the increment. |
| `max_value` | Highest value (default 100), rounded to the increment. |
| `increment` | Step size (default 1, must be > 0). It sets the shown decimals. |
| `value` | Initial value (default 0), rounded and clamped. |
| `config` | Optional dict of options, merged with **kwargs. |
| `**kwargs` | Options from ClassicSliderWidgetConfig. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `automaticReset` | — | Value the slider returns to after release (null = none). It is sent to Python after the final value. |
| `backgroundColor` | `'#444'` | Background color of the tile (Python default '#444', JS default '#333'). CSS string or RGB(A) list 0-1. |
| `continuousUpdates` | `False` | true sends values while dragging (throttled) and shows a 🔄 icon; false sends only on release with an 'accepted' flash. |
| `direction` | `'horizontal'` | 'horizontal' \| 'vertical'. |
| `handleColor` | `'#ccc'` | Color of the draggable handle (CSS variable --handle-color). |
| `increment` | `1` (browser) | Set internally from the constructor's increment. The step for snapping and the number of decimals shown. |
| `maxContinuousUpdatesPerSecond` | `10` (browser) | Maximum continuous update rate in Hz (default 10). Read once when the widget is built. |
| `max_value` | `100` (browser) | Set internally from the constructor's max_value. |
| `min_value` | `0` (browser) | Set internally from the constructor's min_value. |
| `snapToTicks` | `False` | true snaps the dragged value to the nearest entry in ticks instead of to the increment. |
| `stemColor` | `'#888'` | Color of the slider track/stem (CSS variable --stem-color). |
| `text_color` | `'#fff'` | Color of the title and value text. |
| `ticks` | `[]` | List of values drawn as tick marks on the track. Python rounds and clamps them into the range. |
| `title` | `''` (browser) | Title text (default: the widget id), inserted as HTML. |
| `title_position` | `'top'` (browser) | Where the title sits: the CSS styles 'top' and 'left' (JS default 'top'). Set as data-title-position. |
| `value` | `0` (browser) | Set internally. The current value, sent from Python's value property. |
| `valuePosition` | `'center'` | Where the value label sits relative to the track: the CSS styles 'center' (default) and 'right'. |
| `visible` | `True` | false hides the slider (default true). |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `automaticResetValue` | — | No effect found in the code (Python-only name; the JS reads automaticReset). |
| `titleFontSize` | `10` (browser) | No effect found in the code (declared with JS default 10, but nothing reads it). |
| `titlePosition` | `'top'` | No effect found in the code (Python-only name, default 'top'; the JS reads title_position). |
| `valueFontSize` | `12` (browser) | No effect found in the code (declared with JS default 12, but nothing reads it). |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `click` | Never. No code calls it. | None (never called). |
| `value_changed` | Whenever value is set: by slider_change events from the browser (on release, while dragging with continuousUpdates, and for automaticReset) or from Python, including the constructor. | One positional argument: the new value, rounded and clamped. |

## Methods and properties

| | |
|---|---|
| `value (property, settable)` | Current value. Setting it rounds and clamps, sends it to the browser and fires value_changed. |
| `min_value / max_value / increment (attributes)` | Range and step. Change them with updateConfig(min_value=...). |

## Good to know

- Use title_position, not titlePosition. Python's declared titlePosition is ignored by the browser.
- Any re-render (an updateConfig from Python, or the reset after release when automaticReset is set) rebuilds the track element without its pointerdown listener, so the slider can no longer be dragged until the page reloads.
- value_changed also fires when Python sets value itself.

---
Source: `bilbolab_gui/lib/objects/python/sliders.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
