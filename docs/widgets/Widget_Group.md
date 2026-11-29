# Widget_Group

![Widget_Group](../images/widgets/Widget_Group.gif)

A grid container that places child widgets in cells addressed by row/column with a width/height span, like a page. It is the base of Grid and ParameterTable and the page type inside a GroupPageWidget.

Category: [Groups](../Widget-Reference.md#groups)  
Import: `from bilbolab_gui.widgets import Widget_Group`

## Example

```python
from bilbolab_gui.widgets import Widget_Group

group = Widget_Group(group_id='indicators', rows=2, columns=4, title='Indicators', show_title=True,
                     border_color=[0.36, 0.61, 0.86])
group.addWidget(link, row=1, column=1, width=2, height=2)
page.add(group, row=1, column=1, width=16, height=5)
```

## Arguments

| Argument | Meaning |
|---|---|
| `group_id` | Unique id of the group (no spaces, slashes or colons); auto-generated with prefix 'group_' when None. |
| `**kwargs` | Any option of Widget_GroupConfig. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `background_color` | `'transparent'` | Background of the group (color list or CSS string). Default 'transparent'. |
| `border_color` | `'#444'` | Border color. The default '#444' is replaced by the theme variable --group-border so themes can restyle it; any other value is used as is. Width comes from border_width. |
| `columns` | `10` | Number of grid columns (repeat(columns, 1fr)). Python and JS default 10. |
| `fill_empty` | `True` | True fills every unoccupied cell with a placeholder div (dashed outline in the legacy theme, invisible in the modern theme unless the grid overlay is on). Default True. |
| `fit` | `True` | True: all rows are squeezed into the group's height (rows of 1fr, no scrolling). False: rows get a fixed height computed from the column width times non_fit_aspect_ratio, and the grid scrolls vertically. Default True. |
| `gap` | `2` (browser) | Gap between grid cells in px; also used when computing cell height for fit=false. Left to the frontend (default 2) unless set. |
| `non_fit_aspect_ratio` | `1` (browser) | Only when fit is false: row height = cell width x this ratio (1 = square cells). Left to the frontend (default 1) unless set. |
| `rows` | `10` | Number of grid rows. Used for child placement checks in Python and for the CSS grid (repeat(rows, 1fr) when fit is true). Python and JS default 10. |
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
| `first_built` | Inherited from Widget: when the widget was first built in the frontend. | As defined by the base Widget. |

## Methods and properties

| | |
|---|---|
| `addWidget(widget, row=None, column=None, width=1, height=1) -> Widget` | Place a child at a 1-based cell with a span in cells; with row or column None the first free spot is used. Raises if the space is out of bounds or occupied. Containers/stacks are wrapped automatically. |
| `removeWidget(widget)` | Remove a child (raises ValueError if it is not in the group). |
| `updateConfig(**kwargs)` | Change options and re-send the configuration and all children to the frontend. |
| `getChildren() -> dict` | The children by id. |

## Good to know

- updateConfig() only changes keys that are 'in' the config; options left at None (non_fit_aspect_ratio, title_on_hover, tabs, gap, title_bottom_border) count as absent, so updateConfig(gap=4) is silently ignored unless the option was set in the constructor.
- Rows and columns are 1-based and the default grid is 10x10; addWidget raises when the child does not fit.
- updateConfig() rebuilds every child in the browser (full update), so frontend-only state of the children is lost.

---
Source: `bilbolab_gui/lib/objects/objects.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
