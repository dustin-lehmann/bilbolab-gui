# Pages and categories

Everything you see in the browser belongs to one `GUI`. This page explains its parts and what you can do
with each of them.

![The parts of the GUI](images/gui-parts.png)

| | Part | In Python |
|---|---|---|
| 1 | **Categories** in the sidebar, also nested | `Category`, `gui.addCategory()`, `category.addCategory()` |
| 2 | **Pages** of the open category, as tabs | `Page`, `category.addPage()` |
| 3 | **Top bar** of the open category | `category.headbar` |
| 4 | **The page itself**: a grid of cells for your widgets | `page.add(widget, row, column, width, height)` |
| 5 | **Terminal** | `gui.print()`, commands: [Terminal and commands](Terminal-and-Commands.md) |
| 6 | **Bottom area of the category**: changes with the category | `category.bottom_group` |
| 7 | **Shared bottom area**: always visible, whatever page is open | `gui.bottom_group` |
| 8 | **Emergency button** | `gui.callbacks.emergency_stop` |

The example that produced the picture:

```bash
python -m examples.getting_started.structure_example
```

## Categories

A category is an entry in the sidebar. A click opens it and shows its pages.

```python
from bilbolab_gui import GUI, Category, Page

robots = Category(id='robots', name='Robots', icon='🤖')
gui.addCategory(robots)

bilbo1 = Category(id='bilbo1', name='BILBO 1', icon='1')
robots.addCategory(bilbo1)          # a category inside a category, indented under its parent
```

| Argument | Meaning |
|---|---|
| `id` | unique among the categories of the same parent; part of every widget's path |
| `name` | text in the sidebar (default: the id) |
| `icon` | a character or emoji, or the path of a `.png`, `.jpg` or `.svg` image |
| `max_pages` | how many pages the category can have (default 10). With `max_pages=1` the tab bar is hidden and the one page fills the space |
| `bottom_group_size` | `[rows, columns]` of the category's bottom area, see [below](#the-bottom-areas) |

`gui.removeCategory(category)` and `category.removeCategory(sub)` remove a category again, also while the
page is open in a browser.

## Pages

A page is a tab of its category, and a grid of cells to place widgets on.

```python
overview = Page(id='overview', name='Overview')
robots.addPage(overview)
overview.add(plot, row=1, column=1, width=30, height=10)
```

| Argument | Meaning |
|---|---|
| `id` | unique within the category |
| `name` | text of the tab (default: the id) |
| `grid_size` | `(rows, columns)` of this page's grid (default: the GUI's, normally 18 × 50) |

`category.addPage(page, position=2)` puts the page at a given place in the tab bar; `category.removePage(page)`
removes it.

### The grid

**18 rows and 50 columns is only the default.** A page with few large widgets is easier to lay out on a
coarse grid:

```python
buttons = Page(id='buttons', name='Buttons', grid_size=(4, 6))   # 4 rows, 6 columns
robots.addPage(buttons)
buttons.add(start, row=1, column=1, width=2, height=1)
```

To change the default for all pages, give the GUI the options `rows` and `columns`:

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, options={'rows': 12, 'columns': 24})
```

Rows and columns are counted from 1. The cells always fill the page, so with fewer cells each one is bigger.
Press **Alt+G** in the browser to see the cells while arranging things. A page takes the GUI's default when it
is added to its category, so add the page first and the widgets after.

Widgets that should arrange themselves (stacks, tabs, sections that fold away) are described in
[Layout](Layout.md).

### Adding and removing widgets

```python
page.add(widget, row=3, column=1, width=6, height=2)   # leave out row and column: the next free place
page.removeWidget(widget)
page.clear()                                           # removes all widgets of the page
```

All of these also work while a browser shows the page; it updates at once.

## The top bar of a category

Each category has a bar above its page tabs: one row of 20 cells, shown while the category is open. It
suits things that belong to the whole category, like a status line or the robot's name.

```python
robots.headbar.addWidget(TextWidget(widget_id='fleet', text='Fleet: 3 robots'),
                         row=1, column=15, width=4, height=1)
```

`options={'enable_top_bar': False}` removes the bar from the GUI.

## The bottom areas

Next to the terminal there are two areas for widgets that should stay in view while you change pages.

**The shared bottom area** (7, next to the emergency button) is the same in every category and on every
page: a good place for the battery, the connection, or a stop button. It is a grid of 3 × 3 cells unless
you set `bottom_group_size`:

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, options={'bottom_group_size': [2, 4]})

gui.bottom_group.addWidget(battery, row=1, column=1, width=2, height=1)
gui.bottom_group.addWidget(speed, row=2, column=1, width=4, height=1)
```

**The bottom area of a category** (6) changes with the open category, for controls that belong to it. It
needs room in the bar, so switch it on for the GUI with `category_bottom_group_size`, and give each category
that uses it a `bottom_group_size`:

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, options={'category_bottom_group_size': [2, 4]})

robots = Category(id='robots', name='Robots', bottom_group_size=[2, 4])
robots.bottom_group.addWidget(stop_all, row=1, column=1, width=4, height=2)
```

`category_bottom_width` (default `0.4`) sets the share of the bar this area takes. Categories without a
bottom area leave it empty.

## Highlighting a part of the GUI

A coloured frame with a soft inner glow draws the eye to something that is live, e.g. red while a robot is armed.
It works on a whole category (head bar, page tabs and pages, while that category is shown) and on any widget or
group, with the same look and the same arguments. It never blocks the mouse.

```python
category.setHighlight([0.9, 0.2, 0.2], label='ARMED')      # whole category
group.setHighlight([0.2, 0.6, 1.0])                          # one group (or any widget)
button.setHighlight([1.0, 0.6, 0.1], pulse=True, width=3)    # breathing glow, thicker line
category.setHighlight(None)                                  # off
```

`label` puts a small tag on the top edge, `pulse` lets the glow breathe slowly, `width` is the line in px, `strength` (0..1) how strong line and glow are
(0.4 gives a light tint). The
highlight is part of the object's state: a browser that connects later shows it too. Calling it with the same
values again sends nothing, so it can be set from an update loop.

## The emergency button

The button in the lower right corner is there so that anyone at the screen can stop the robots with one
click. Pressing it shows "Emergency Stop!" over the page and calls `gui.callbacks.emergency_stop` in your
program:

```python
def stop_everything(*args, **kwargs):
    for robot in robots:
        robot.stop()

gui.callbacks.emergency_stop.register(stop_everything)
```

From the keyboard: **Space** arms it (the button lights up for 3 seconds) and a second **Space** within that
time triggers it, so one stray key press does not stop anything.

It does nothing by itself: **what stops is what your function does.** It is a button on a web page, so it
depends on the network and on your program running; it does not replace a real emergency stop on the robot.

To remove it, set `enable_emergency_stop` to `False`; the shared bottom area then takes its place:

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, options={'enable_emergency_stop': False})
```

## Options of the GUI

All of them go into `GUI(..., options={...})`. Two more arguments of `GUI` choose the front end itself:
`frontend` and `frontend_extensions`, for [widgets of your own](Your-Own-Widgets.md).

| Option | Default | Meaning |
|---|---|---|
| `logo_path` | `''` | an image file (PNG, JPG, SVG) shown instead of BILBOLab's logo, see [Your own widgets](Your-Own-Widgets.md#your-own-logo) |
| `icon_path` | `''` | an image file (PNG, SVG, ...) for the browser tab instead of BILBO's icon |
| `title` | `''` | the browser tab title instead of BILBOLab |
| `announce` | `True` | announce the GUI in the local network (UDP broadcast, port 8396), so the Mac app (`tools/macos-app`) finds it |
| `rows`, `columns` | `18`, `50` | grid of the pages that do not set their own `grid_size` |
| `enable_emergency_stop` | `True` | show the emergency button |
| `enable_terminal` | `True` | show the terminal |
| `enable_top_bar` | `True` | show the top bar of the categories |
| `bottom_group_size` | `[3, 3]` | rows and columns of the shared bottom area |
| `category_bottom_group_size` | `None` | rows and columns of the categories' bottom areas; `None`: no such area |
| `category_bottom_width` | `0.4` | share of the bottom bar for the category's area |
| `allow_multiple_instances` | `False` | `False`: a second browser window on the same computer asks which window to use |
| `show_message_rate` | `True` | show the messages per second in the top right corner |
| `message_rate_warning` | `200` | from this many messages per second the number turns into a warning |

## Hidden pages

A widget on a page that is not shown does not apply `updateConfig(...)` at once: the browser keeps the latest
configuration and applies it when the page is shown. Values (`widget.value = ...`) and function calls are applied
at once. Plots, the map and the 3D view do not draw while hidden; plots keep collecting their data.

## Click on a category

`category.callbacks.click` is called when the category's button in the sidebar is clicked:

```python
robots.callbacks.click.register(lambda *args, **kwargs: print('Robots opened'))
```
