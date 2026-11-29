# Layout

## The grid

A page is a grid, 18 rows by 50 columns unless you give it another `grid_size`. A widget is placed by row,
column, width and height, counted in cells and starting at 1:

```python
page.add(plot, row=1, column=1, width=30, height=10)
page.add(table, row=11, column=1, width=30, height=8)
```

Press **Alt+G** in the page to see the cells while you arrange things.

## Layout nodes

For anything that should adapt, use the nodes from `bilbolab_gui.layout`. A node is a widget: it goes on the
grid like any other, and it takes children with `add()`. Nodes nest in each other.

| Node | What it does |
|---|---|
| `Grid(id, rows, columns)` | a grid of its own inside one cell range |
| `Stack(id, direction='vertical' or 'horizontal', gap=6)` | children in a row or column; each with `size=<px>` (fixed) or `grow=<weight>` (shares the rest) |
| `Tabs(id)` | one child at a time: `tabs.add(child, title='Map')`, `tabs.select(child)` |
| `Collapsible(id, title=..., child=...)` | a child that folds away under its title; `collapse(True)` from Python |

```python
from bilbolab_gui.layout import Grid, Stack, Tabs, Collapsible

side = Stack('side', direction='vertical', gap=6)
page.add(side, row=1, column=39, width=12, height=18)

drive = Grid('drive', rows=2, columns=2)
drive.add(start, row=1, column=1, width=1, height=1)
drive.add(stop, row=1, column=2, width=1, height=1)
drive.add(speed, row=2, column=1, width=2, height=1)

side.add(Collapsible('drive_box', title='Drive', child=drive), size=160)
side.add(log_text, grow=1)          # takes what is left; more when "Drive" is folded
```

Try them:

```bash
python -m examples.layout.nodes_example
```

## Earlier classes

`Widget_Group` (a bordered grid with an optional title), `GroupPageWidget` with `PagedWidgetGroup` (tabs) and
the container classes are still there and still work; `examples/layout/layout_example.py` shows them. New
pages are easier with the nodes above.
