# Table

![Table](../images/widgets/Table.gif)

A data table with typed columns (text, text input, number, slider, checkbox, indicator, select, multi-select, button), rows and optional collapsible row groups. Python owns the values; edits in the browser arrive as requests that Python accepts by setting the cell.

Category: [Tables](../Widget-Reference.md#tables)  
Import: `from bilbolab_gui.widgets import Table`

## Example

```python
from bilbolab_gui.widgets import Table, TableGroup, TextColumn, NumberColumn, CheckboxColumn

table = Table(widget_id='fleet')
table.add_column(TextColumn(id='name', title='Robot', width=0.4))
table.add_column(NumberColumn(id='volt', title='Battery [V]', increment=0.1, width=0.3))
table.add_column(CheckboxColumn(id='armed', title='Armed', width=0.3))
lab = TableGroup(id='lab', title='Testbed', collapsible=True)
table.items[lab.id] = lab
lab._table = table
row = lab.make_row(name='bilbo1', volt=16.4, armed=True)
page.add(table, row=1, column=1, width=30, height=8)
row['volt'].set(16.1)
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Id of the widget; auto-generated when None. |
| `**kwargs` | Common widget options. The table-level options below are accepted but are column options in the frontend. |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `background_color` | — | As a table option: no effect found in the code. As a Column field: background of the header cell and the column's cells (Python Column default [1, 1, 1, 0.05]). |
| `enabled` | — | No effect found in the code. (Also not read for columns, although Column has an enabled field.) |
| `title` | — | As a table option: no effect found in the code. As a Column field: header text of the column (JS default ''). |
| `title_color` | — | As a table option: no effect found in the code. As a Column field: header text color (Python Column default [1, 1, 1, 0.7]). |
| `title_font_align` | — | As a table option: no effect found in the code. As a column setting: header text-align (JS default 'center'); not a Python Column field. |
| `title_font_family` | — | As a table option: no effect found in the code. As a column setting: header font family (JS default 'sans-serif'); not a Python Column field but passed through when set on the column config. |
| `title_font_size` | — | As a table option: no effect found in the code. As a Column field: header font size in pt (Python Column default 8, JS default 11). |
| `width` | — | As a table option: no effect found in the code (the JS Table never reads it). As a Column field: column width, 'auto', a CSS length like '100px', a number 0-1 as a fraction of the table width (0.3 = 30%), or >1 as px. |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `cell.callbacks.update` | cell.set() was called. | (cell: Cell) |
| `cell.callbacks.update_request` | The user committed an edit in a text-input cell or clicked a button cell (event 'cell_edit'). | (value) - the requested value (input text, or the button cell's value). |
| `column_added` | A column was added via make_column/add_column. | (column: Column) |
| `column_deleted` | A column was deleted via delete_column. | (column: Column) |
| `first_built` | Once, when a browser shows the widget for the first time (it is built while visible). | No arguments. |
| `group_added` | When a group was added with add_group() or make_group(). | The group. |
| `group_deleted` | When a group was removed with remove_group(). | The group. |
| `row_added` | A row was added via make_row/add_row (table or group). | (row: Row) |
| `row_deleted` | A row was deleted via delete_row/Row.delete(). | (row: Row) |

## Methods and properties

| | |
|---|---|
| `make_column(*, column_type, id=None, **kwargs) -> Column` | Create a column of the given class (e.g. TextColumn) and add it. |
| `add_column(column) -> Column` | Add a column object; existing rows get a cell with its default_value. |
| `delete_column(column: str \| Column)` | Remove a column from Python and its cells from ungrouped rows. |
| `make_row(*, id=None, **values) -> Row` | Create a row; keyword args named after column ids set the cell values, highlight/row_background_color set row fields. |
| `add_row(row) / delete_row(row: str \| Row)` | Add a Row object or remove a row. |
| `get_row(row) / table['row_id'] -> Row \| None` | Look up a top-level row by id. |
| `row['column_id'] -> Cell; row['column_id'] = value` | Get a cell, or set its value (calls cell.set). |
| `cell.set(value)` | Set a cell value and send it to the browser; IndicatorCell takes a label string, a 4-element RGBA list, [color, label] or {'color', 'label'} and also has .color/.label setters; MultiSelectCell takes a list or 'a,b' string. |
| `cell.update_request(value)` | Called by the table when the browser requests an edit; fires cell.callbacks.update_request and the update_request event. Accept by calling cell.set(value). |
| `accept_cell(row_id, column_id, value) / reject_cell(row_id, column_id)` | Confirm or reject a pending edit in a cell that supports it (text input). |
| `mark_cell_dirty(row_id, column_id) / mark_cell_clean(row_id, column_id)` | Add/remove the 'dirty' style on a cell's input. |
| `TextColumn(id, title, width, text_color='white', font_size=8, font_family, font_align='center', padding)` | Read-only text. |
| `TextInputColumn(..., input_color, text_color, font_size, font_family, font_align)` | Editable text; Enter/commit sends an update_request. |
| `NumberColumn(..., increment=1, align='center')` | Read-only number formatted to the decimals of increment. |
| `SliderColumn(..., min_value=0, max_value=100, increment=1)` | Slider bar; dragging only changes it in the browser (no request is sent to Python). |
| `CheckboxColumn(...)` | Checkbox; clicking only changes it in the browser (no request is sent to Python). |
| `IndicatorColumn(...)` | Colored dot with an optional label. |
| `SelectColumn(..., options={id: label}, select_color, text_color, font_size=12, font_family, font_align, active=True)` | Single-select dropdown; value is the option id. Choosing only changes it in the browser. MultiSelectColumn is the multi-choice variant (max_labels_inline, placeholder). |
| `ButtonColumn(..., color, text_color)` | Button showing the cell value; a click sends an update_request with that value. |
| `TableGroup(id, title, title_color='white', collapsible=False, group_color)` | A titled, optionally collapsible block of rows. group.make_row(id=None, **values) / group.add_row(row, index=None) / group.delete_row(row) manage its rows. |

## Good to know

- Every editable cell (text input, checkbox, slider, select, multi-select, button) sends edits to Python as cell.callbacks.update_request(value).
- Groups: table.make_group(...) / add_group(group) / remove_group(id), also while the page is open.
- add_column() and delete_column() also work while the page is open; existing rows get the new cells.

---
Source: `bilbolab_gui/lib/objects/python/table.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
