# InputWidget

![InputWidget](../images/widgets/InputWidget.gif)

A single-line text field with a title that commits its text to Python on Enter. Python can parse the text as int or float and run a validator, and the field then shows an accept flash or an error with a tooltip.

Category: [Inputs](../Widget-Reference.md#inputs)  
Import: `from bilbolab_gui.widgets import InputWidget`

## Example

```python
from bilbolab_gui.widgets import InputWidget

gain = InputWidget(widget_id='gain', title='Gain 0–10:', title_position='left', datatype='float', value=2.5,
                   validator=lambda x: 0 <= x <= 10, inputFieldWidth='80px')
page.add(gain, row=1, column=1, width=10, height=1)
gain.callbacks.value_changed.register(lambda value, *args, **kwargs: print('gain', value))
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id; also the default title. |
| `value` | Initial value (keyword-only, default None, shown as an empty field). It is not validated. |
| `datatype` | 'int' \| 'float' \| None. Committed text is parsed to this type; None keeps the stripped string. |
| `validator` | Optional function(typed_value) -> bool. A False result or an exception rejects the input. |
| `config` | Optional dict of options, merged with **kwargs. |
| `**kwargs` | Options from InputWidgetConfig. If tooltip is not given, it is set to 'Datatype: <datatype>'. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `color` | `'transparent'` | Background color of the tile (default 'transparent'). |
| `commit_on_blur` | `False` | true also commits the text when the field loses focus, if it is not empty. Otherwise leaving the field restores the last accepted value. |
| `inputFieldAlign` | `'center'` | Text alignment inside the field (CSS text-align, e.g. 'center' \| 'left' \| 'right'; default 'center'). |
| `inputFieldColor` | `[1, 1, 1, 0.8]` | Background color of the input field (Python default [1, 1, 1, 0.8]). |
| `inputFieldFontSize` | `11` | Font size of the field text. A number means pt at build time but px when changed later via updateConfig; a string is used as given. |
| `inputFieldPosition` | `'center'` | Horizontal placement of the field: 'center' \| 'right' (4 px margin); anything else uses the default layout. |
| `inputFieldWidth` | `'100%'` | Width of the input field as a CSS length (default '100%'). null clears it. |
| `inputFieldtext_color` | `'#000'` (browser) | Text color inside the input field (JS default '#000'). This is the name the browser reads. |
| `text_color` | `[1, 1, 1]` | Title color (Python default [1, 1, 1]). |
| `title` | `''` (browser) | Title text (default: the widget id), inserted as HTML. An empty title hides it. |
| `title_position` | `'top'` | 'top' \| 'left' title placement (default 'top'). |
| `value` | `''` (browser) | Set internally from Python's value. The text shown in the field; None is shown empty. |
| `visible` | `True` | false hides the widget. |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `inputFieldTextColor` | `[0, 0, 0]` | No effect found in the code. It is a Python-only name (default [0, 0, 0]); the JS reads inputFieldtext_color. |
| `titlePosition` | `'top'` (browser) | No effect found in the code (the JS default exists, but the code reads title_position). |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `value_changed` | When a value passes the datatype and validator checks: on a commit from the browser (Enter, or blur with commit_on_blur) or when Python calls setValue/sets value. It does not fire for rejected input. | One positional argument: the typed value (int, float, str or None). |

## Methods and properties

| | |
|---|---|
| `value (property, settable)` | Current typed value. Setting it validates; invalid values are silently ignored, and valid ones are sent to the browser and fire value_changed. |
| `setValue(value, send_update=True) -> (bool, str \| None)` | Validates and sets the value. Returns (True, None) or (False, error message); with send_update it resends the configuration. |
| `datatype (attribute)` | 'int' \| 'float' \| None used to parse input. |
| `validator (attribute)` | The optional validation function. |

## Good to know

- Use inputFieldtext_color for the field's text color. The Python-declared inputFieldTextColor is ignored by the browser.
- Without commit_on_blur, text typed but not confirmed with Enter is thrown away when the field loses focus.
- After a rejected commit, the field shows the last valid value and a red tooltip with the error for 3 s.

---
Source: `bilbolab_gui/lib/objects/python/text_input.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
