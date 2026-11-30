# Layout

## The grid

A page is a grid, 18 rows by 50 columns unless you give it another `grid_size` (see
[Pages and categories](Pages-and-Categories.md#the-grid)). A widget is placed by row,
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

## Frames and titles

`Grid` (and `Widget_Group`, the class it is built on, with `addWidget()` instead of `add()`) can draw a frame
and a title around its cells:

```python
drive = Grid('drive', rows=2, columns=2, title='Drive', show_title=True, border_color=[0.36, 0.61, 0.86])
```

Every option is on its page in the [Widget reference](widgets/Grid.md).

## Pages inside a page

`GroupPageWidget` holds several grids (`PagedWidgetGroup`) and shows one at a time, switched with a bar of
buttons or icons. Where `Tabs` takes any child, each page here is a grid of its own:

```python
from bilbolab_gui.widgets import GroupPageWidget, PagedWidgetGroup

pages = GroupPageWidget(group_id='modes', group_bar_style='buttons')
manual = PagedWidgetGroup(group_id='manual', title='Manual', rows=4, columns=6)
manual.addWidget(joystick, row=1, column=1, width=3, height=4)
pages.addGroup(manual)
page.add(pages, row=1, column=1, width=20, height=10)
```

`examples/layout/layout_example.py` shows frames, nested grids and pages inside a page.
