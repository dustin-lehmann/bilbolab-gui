# ParameterTable

![ParameterTable](../images/widgets/ParameterTable.gif)

An editor for a set of parameters built from a dataclass, any object or a dict: one row per field with a number/text input, checkbox or select, plus a footer with status text, Revert and Apply. Edits are collected and only written to the target on Apply.

Category: [Tables](../Widget-Reference.md#tables)  
Import: `from bilbolab_gui.widgets import ParameterTable`

## Example

```python
import dataclasses
from bilbolab_gui.widgets import ParameterTable

@dataclasses.dataclass
class Settings:
    max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s'})
    limiter: bool = True

settings = Settings()
table = ParameterTable('settings', settings, title='Robot', show_title=True)
page.add(table, row=1, column=1, width=14, height=6)
table.callbacks.applied.register(lambda changes, *args, **kwargs: print(changes))
```

## Arguments

| Argument | Meaning |
|---|---|
| `table_id` | Id of the widget; child widgets get ids '<table_id>_<field>', '<table_id>_status', '_revert', '_apply'. |
| `target` | Required. A dataclass instance, any object (attributes) or a dict whose values are edited. Raises ValueError when None. |
| `parameters` | Which fields to show, as names or Parameter objects (name, label, min, max, unit, choices, help). Default: all fields of a dataclass (metadata keys label/min/max/unit/choices/help are read) or all keys of a dict; required for other objects. |
| `**kwargs` | Grid options (Widget_GroupConfig). |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `background_color` | `'transparent'` | Background of the group (color list or CSS string). Default 'transparent'. |
| `border_color` | `'#444'` | Border color. The default '#444' is replaced by the theme variable --group-border so themes can restyle it; any other value is used as is. Width comes from border_width. |
| `columns` | `10` | Grid columns. ParameterTable sets it to 12 unless given; the editors span 12 columns and the footer uses columns 1-12, so fewer than 12 makes the constructor raise. |
| `fill_empty` | `True` | True fills every unoccupied cell with a placeholder div (dashed outline in the classic look; in the dark and light looks visible while Alt+G shows the grid). Default True. |
| `fit` | `True` | True: all rows are squeezed into the group's height (rows of 1fr, no scrolling). False: rows get a fixed height computed from the column width times non_fit_aspect_ratio, and the grid scrolls vertically. Default True. |
| `gap` | `2` (browser) | Gap between grid cells in px; also used when computing cell height for fit=false. Left to the frontend (default 2) unless set. |
| `non_fit_aspect_ratio` | `1` (browser) | Only when fit is false: row height = cell width x this ratio (1 = square cells). Left to the frontend (default 1) unless set. |
| `rows` | `10` | Grid rows. ParameterTable sets it to number of parameters + 1 (one row per parameter plus the footer) unless given; a smaller value makes the constructor raise because the editors do not fit. |
| `scrollbar_handle_color` | `'#888'` | Color of the scrollbar thumb (CSS variable --scrollbar-thumb-color); only applied when fit is false. Default '#888'. |
| `show_scrollbar` | `False` | Only when fit is false: true forces a visible scrollbar (overflow-y: scroll, stable gutter); false hides the custom scrollbar while still allowing scrolling. Python default False, JS default True; Python always sends its value. |
| `show_title` | `False` | Shows a title bar above the grid with the title text. Default False. In a GroupPageWidget the title is also used as the tab label. |
| `tabs` | `False` (browser) | If truthy, a static strip is inserted above the grid showing the text 'Tabs' (for true) or the given string. It has no tab behaviour. Left to the frontend (default false) unless set. |
| `title` | `''` | Text of the title bar. Only shown when show_title is true. |
| `title_bottom_border` | `True` (browser) | False removes the line under the title bar. Left to the frontend (default true) unless set. |
| `title_color` | `[1, 1, 1, 0.8]` | Title text color (color list or CSS string). Python default [1, 1, 1, 0.8], JS default '#fff'. |
| `title_font_size` | `10` | Title font size in pt. Default 10. |
| `title_position` | `'center'` | CSS text-align of the title: 'left', 'center' or 'right'. Default 'center'. |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `title_on_hover` | `False` (browser) | No effect found in the code. |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `applied` | apply() wrote at least one pending edit to the target (Apply button or a call). | (changes: dict) - {name: value} of the written edits. |
| `changed` | An editor was changed in the GUI (not yet applied). Not fired while refresh() loads values. | (name: str, value) - parameter name and the new value (choices mapped back to the original choice object, booleans as bool). |
| `first_built` | Inherited from Widget. | As defined by the base Widget. |
| `reverted` | revert() threw the pending edits away (Revert button or a call). | No arguments. |

## Methods and properties

| | |
|---|---|
| `apply() -> dict` | Write the pending edits to the target, clear them, update the status line and return the changes. |
| `revert()` | Drop the pending edits and show the target's values again. |
| `refresh()` | Re-read the target (after it changed elsewhere) and update the editors; pending edits are kept and shown instead. |
| `pending (dict attribute)` | The edits not yet applied, {name: value}. |
| `editors (dict attribute)` | The editor widget per parameter name. |

## Good to know

- The editor type is chosen from the current value: choices -> select, bool -> checkbox, int/float -> numeric input with min/max validation, anything else -> plain text input.
- An edit equal to the target's current value removes the pending entry, so the status shows 'No changes' again.
- Limits only apply to int/float fields; the min/max and help text are shown in the editor tooltip.

---
Source: `bilbolab_gui/lib/objects/python/parameters.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
