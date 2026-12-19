# Layout files and the editor

A GUI can be built in Python, widget by widget, or drawn in a graphical editor. The editor keeps the layout
(which widgets, where, with which options) in a YAML file; the Python program loads that file and only adds
what should happen. Widgets are reached by their id, so moving or restyling them never touches the program.

![The layout editor](images/layout-editor.png)

## The editor

```bash
python -m bilbolab_gui.design edit robot.gui.yaml
```

This opens the layout as a normal GUI with a panel next to it. The file is created if it does not exist.

The panel has three parts. On top, the **tree**: categories as folders, their pages, and the widgets on each
page. Below it two tabs: **Widgets**, a picture of every widget there is, and **Properties** of whatever is
selected.

| | |
|---|---|
| **Add a widget** | drag it from the *Widgets* tab to where it should go on the page, or click it: it then goes to the first free place, or into the layout node (`Grid`, `Stack`, ...) that is selected |
| **Arrange** | drag a widget to move it, drag a handle to resize it. Arrow keys move by one cell, Shift+arrows resize |
| **Properties** | click a widget on the page or in the tree and change its id, cells and options. Empty means the default. *All options* lists every option of the widget, with its description as a tooltip |
| **Pages and categories** | the small buttons that appear on a row of the tree: add a page or a category inside a category, delete. The button at the top right of the tree adds a category. Double-click a name to rename it |
| **Top bar and bottom areas** | they are entries of the tree: *Top bar* and *Bottom area* in each category, and *Bottom area* (on every page) at the end. Drag widgets into them like onto a page, or select the entry and click a widget. A category's bottom area is off until you select it and give it a size; the sizes of the bottom areas are set in *Properties* |
| **Preview** | switches the overlay off so the widgets can be tried |
| **Keys** | Ctrl/Cmd+S save, Ctrl/Cmd+Z undo, Shift+Ctrl/Cmd+Z redo, Ctrl/Cmd+D duplicate, Del delete, Esc deselect |

Widgets inside a layout node are selected in the tree; only the widgets directly on a page or in an area can
be dragged. An empty top bar takes no room on the page, so its first widget is added by selecting *Top bar*
in the tree and clicking the widget.
Tables, plots and other widgets that need data are placed here and filled in the program.

## The Python files

With *Write the Python files when saving* ticked, saving `robot.gui.yaml` also writes two files next to it:

**`robot.py`** is the program, and it is yours. It starts with one empty function per widget:

```python
from robot_ui import gui, ui, start


def on_start_click():
    # Button 'start' (main/home): click
    pass


def on_speed_value_changed(value):
    # SliderWidget 'speed' (main/home): value_changed
    pass


# === START (keep this at the end of the file) ===
if __name__ == '__main__':
    start(globals())
    while True:
        time.sleep(0.1)
```

Fill in the functions and run it with `python robot.py`. When the layout changes, saving adds functions for
the new widgets above the START line. Nothing you wrote is changed, and functions whose widget is gone are
only reported.

**`robot_ui.py`** is written again on every save. It loads the layout and lists each widget with its class,
so the editor of your choice completes `ui.start` and `ui.speed.value`.

The same from the command line:

```bash
python -m bilbolab_gui.design new robot.gui.yaml         # a starter layout and its program
python -m bilbolab_gui.design generate robot.gui.yaml    # write or update the program for a layout
```

`--all-events` writes a function for every callback of a widget instead of the main one.

## How functions find their widget

A function named `on_<widget id>_<callback>` is connected to that callback when the program starts:

```python
def on_start_click(): ...               # the click of the widget 'start'
def on_speed_value_changed(value): ...  # the slider 'speed'
def on_drive_position_changed(x, y): ...
```

- A function takes as many of the callback's arguments as it wants: none, `value`, or `*args, **kwargs`.
- If two widgets have the same id on different pages, put the page in front: `on_home_start_click`,
  `on_settings_start_click`. A name that fits both is an error that says so.
- A function starting with `on_` that fits no widget gives a warning with the closest name.

The panel shows the names for the selected widget under *Functions in Python*.

## Widgets in the program

```python
ui.speed.value = 3                      # by id
ui.main.home.speed                      # with category and page, when the id alone is not unique
ui['main/home/side/stop']               # by path
ui.main.home()                          # the Page object itself
```

`gui.ui` works for every GUI, also one built in code.

## Bindings

A widget with `bind: controller.gain` in the layout (the *bind* field in the editor) stays in sync with that
value. The name is looked up in your program when it starts, so the program only has to create the object:

```python
controller = Controller()               # has an attribute `gain`
```

```yaml
- {id: gain, type: SliderWidget, row: 4, column: 1, width: 12, height: 2, bind: controller.gain}
- {id: speed, type: DigitalNumberWidget, row: 6, column: 1, width: 6, height: 2,
   bind: {target: robot.speed, direction: to_widget, rate: 20}}
```

See [Callbacks, events and bindings](Callbacks-and-Bindings.md#bindings) for the options.

## The layout file

```yaml
gui: {id: robot}                        # arguments of GUI(...), optional
categories:
  - id: main
    name: Main
    icon: M
    pages:
      - id: home
        name: Home
        grid_size: [18, 50]             # optional
        widgets:
          - {id: start, type: Button, row: 1, column: 1, width: 6, height: 3, text: Start}
          - id: side
            type: Stack
            row: 1
            column: 39
            width: 12
            height: 18
            widgets:
              - {id: stop, type: Button, text: Stop, place: {size: 60}}
```

A widget entry has `id`, `type`, its cells (`row`, `column`, `width`, `height`) and then the options of the
widget, as in the [widget reference](Widget-Reference.md). Children of a layout node go under `widgets`; in a
`Stack` or `Tabs` their placement (`size`, `grow`, `title`) goes under `place`. Categories can also have
`categories`, `headbar` and `bottom_group`, and the file a `bottom_group`, each a list of widgets.

`type` is the class name. A class of your own is named with its module (`type: my_package.widgets.Gauge`) or
registered once with `bilbolab_gui.design.register(Gauge)`, which also puts it into the editor's palette.

## Without the generated files

The generated program is a convenience; the pieces work on their own:

```python
from bilbolab_gui import GUI, design

gui = GUI.load('robot.gui.yaml')        # or design.load(...)
ui = gui.ui

ui.start.callbacks.click.register(lambda *args, **kwargs: gui.print('Start'))   # the usual way
design.connect(gui, globals())          # or: connect the on_... functions and the bindings
gui.start()
```

A loaded GUI is a normal GUI: add more pages and widgets in code as usual.
