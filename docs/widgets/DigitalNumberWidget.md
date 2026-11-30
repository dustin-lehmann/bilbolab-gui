# DigitalNumberWidget

![DigitalNumberWidget](../images/widgets/DigitalNumberWidget.gif)

A numeric readout with fixed-width digits, optional unit, title and value-dependent coloring. Used to display a live measurement such as a speed or angle.

Category: [Displays](../Widget-Reference.md#displays)  
Import: `from bilbolab_gui.widgets import DigitalNumberWidget`

## Example

```python
from bilbolab_gui.widgets import DigitalNumberWidget

speed = DigitalNumberWidget(widget_id='speed', title='Speed', value=0, min_value=0, max_value=9,
                            increment=0.01, unit='m/s')
page.add(speed, row=1, column=1, width=6, height=3)
speed.value = 0.42                                         # from your loop
speed.bind(robot, 'speed', direction='to_widget')          # or keep it in sync
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id; also used as the default title. |
| `value` | Initial number (int or float). |
| `min_value` | Lower bound for the digit width (default 0). |
| `max_value` | Upper bound for the digit width (default 100). |
| `increment` | Rounding step and decimal count of the display (default 1). |
| `warn_on_out_of_bounds` | Stored as an attribute only; no warning is issued anywhere in the code. |
| `**kwargs` | Config options listed under options. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `color` | `[0.5, 0.5, 0.5, 0.0]` | Background color of the whole widget; RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string. Python default [0.5,0.5,0.5,0.0] (transparent), JS default [0,0,0,0]. |
| `color_ranges` | `[]` | List of rules {min, max, min_inclusive, max_inclusive, color} that recolor the value text; the first rule containing the current value wins. Missing min/max mean -/+infinity, bounds are inclusive unless set to False. |
| `increment` | `1` (browser) | Step the displayed value is rounded to; its number of decimal places also sets how many decimals are shown (e.g. 0.01 -> 2 decimals). Set via the constructor argument, not as a config keyword. |
| `max_value` | `100` (browser) | Upper bound used to compute the fixed digit width (for leading-zero padding and the value box width). Values above it are still shown; set via the constructor. |
| `min_value` | `0` (browser) | Lower bound used together with max_value for the digit width; a negative min_value reserves room for a minus sign. Set via the constructor. |
| `show_unused_digits` | `True` | True pads the value with dimmed leading zeros up to the width implied by min_value/max_value (fixed-width display); False shows only the digits of the value. |
| `text_color` | `[1.0, 1.0, 1.0]` | Base text color of the widget (title, and the value when neither a color range nor value_color applies); RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string. |
| `title` | `''` (browser) | Label shown next to or above the value. Python default None, which is replaced by the widget_id. |
| `title_position` | `'left'` | 'top' \| 'left': places the title above or to the left of the value (CSS via data-title-position). Python default 'left', JS default 'top'. |
| `unit` | `''` | Unit string shown small behind the value (e.g. 'deg', 'm/s'); hidden when empty. |
| `value` | `0` (browser) | Current displayed number; set internally from the constructor `value` argument and the `.value` property, not as a config keyword. |
| `value_color` | `[1.0, 1.0, 1.0]` | Static color of the value text when no color range matches (overrides text_color for the value only); RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string, None = use text_color. |
| `warn_on_out_of_bounds` | — | Log a warning when a value outside min_value..max_value arrives (it is clamped either way). |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `title_is_latex` | `False` (browser) | No effect found in the code. |
| `visible` | `True` (browser) | No effect found in the code. |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | Once, when a browser shows the widget for the first time (it is built while visible). | No arguments. |

## Methods and properties

| | |
|---|---|
| `value (property, settable)` | Get/set the displayed number; the setter requires int or float (raises ValueError otherwise) and pushes the value to the browser immediately. |

## Good to know

- Setting min_value, max_value or increment sends the change to the browser at once.
- Values are clamped to min_value..max_value. With warn_on_out_of_bounds, a warning is logged once each time the value leaves the range.
- The browser rounds the value to `increment`, so value=3.14159 with increment=1 shows 3.

---
Source: `bilbolab_gui/lib/objects/python/number.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
