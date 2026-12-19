# SparklineNumber

![SparklineNumber](../images/widgets/SparklineNumber.gif)

A DigitalNumberWidget with a small trace of its recent values drawn behind the number, for showing a trend without a full plot. The trace is scaled between min_value and max_value.

Category: [Displays](../Widget-Reference.md#displays)  
Import: `from bilbolab_gui.widgets import SparklineNumber`

## Example

```python
from bilbolab_gui.widgets import SparklineNumber

pitch = SparklineNumber(widget_id='pitch', title='Pitch', min_value=-30, max_value=30, increment=0.1,
                        unit='deg', show_unused_digits=False)
page.add(pitch, row=1, column=1, width=6, height=3)
pitch.value = 4.2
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
| `history` | `120` | Number of samples kept in the trace (minimum 2, default 120); history * sample_period is the time span shown. Read when the trace is drawn. |
| `increment` | `1` (browser) | Step the displayed value is rounded to; its number of decimal places also sets how many decimals are shown (e.g. 0.01 -> 2 decimals). Set via the constructor argument, not as a config keyword. |
| `max_value` | `100` (browser) | Upper bound used to compute the fixed digit width (for leading-zero padding and the value box width). Values above it are still shown; set via the constructor. |
| `min_value` | `0` (browser) | Lower bound used together with max_value for the digit width; a negative min_value reserves room for a minus sign. Set via the constructor. |
| `sample_period` | `250` | Milliseconds between two trace samples (minimum 50, default 250). The current value is sampled on this clock regardless of how often it is updated; read only once, when the sampler starts. |
| `show_unused_digits` | `True` | True pads the value with dimmed leading zeros up to the width implied by min_value/max_value (fixed-width display); False shows only the digits of the value. |
| `sparkline_color` | — | Color of the trace line and fill; RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string. None uses the theme's --sparkline-color (accent) variable. |
| `sparkline_fill` | `True` | True shades the area under the trace (12 % opacity); False draws only the line. |
| `trace_min` | `None` | Bottom of the trace; None: `min_value`. With `trace_min`/`trace_max` the trace can zoom in (e.g. ±45°) while the number keeps a wider range (±180°); values outside are drawn at the edge. |
| `trace_max` | `None` | Top of the trace; None: `max_value`. |
| `text_color` | `[1.0, 1.0, 1.0]` | Base text color of the widget (title, and the value when neither a color range nor value_color applies); RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string. |
| `title` | `''` (browser) | Label shown next to or above the value. Python default None, which is replaced by the widget_id. |
| `title_position` | `'top'` | 'top' \| 'left': places the title above or left of the value. Default 'top' for this widget in both Python and JS. |
| `unit` | `''` | Unit string shown small behind the value (e.g. 'deg', 'm/s'); hidden when empty. |
| `value` | `0` (browser) | Current displayed number; set internally from the constructor `value` argument and the `.value` property, not as a config keyword. |
| `value_color` | `[1.0, 1.0, 1.0]` | Static color of the value text when no color range matches (overrides text_color for the value only); RGB(A) list 0-1 (0-255 if a channel exceeds 1) or CSS color string, None = use text_color. |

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

- Trace values are clipped to the min_value..max_value range.
- Changing sample_period restarts the sampling clock and keeps the trace.
- Inherits everything else from DigitalNumberWidget (same constructor and .value).

---
Source: `bilbolab_gui/lib/objects/python/number.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
