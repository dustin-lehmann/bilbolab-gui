# Getting started

## Install

Python 3.10 or newer.

```bash
pip install git+https://github.com/dustin-lehmann/bilbolab-gui.git
```

The front end comes built with the package, so Python is all you need. To run the examples, clone the
repository and install it from there:

```bash
git clone https://github.com/dustin-lehmann/bilbolab-gui.git
cd bilbolab-gui
pip install -e .
python -m examples.getting_started.hello
```

Open the address the program prints, for example `http://192.168.1.20:8400/gui`.

## The structure of a GUI

```
GUI
└── Category      an entry in the sidebar (categories can also hold categories)
    └── Page      a tab at the top; a grid of cells, 18 rows by 50 columns unless you choose another size
        └── widgets and layout nodes
```

Around the pages there is more: a bar on top of each category, a terminal, two areas at the bottom for widgets
that stay in view whatever page is open, and an emergency button. All of it is explained, with a picture, in
**[Pages and categories](Pages-and-Categories.md)**.

```python
import time
from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.widgets import Button, TextWidget

gui = GUI(id='demo', host=getHostIP(), run_js=True)

category = Category(id='main', name='Main', icon='M')
gui.addCategory(category)
page = Page(id='home', name='Home')
category.addPage(page)

label = TextWidget(widget_id='label', text='Clicks: 0', font_size=16)
button = Button(widget_id='button', text='Click me', color=[0.2, 0.45, 0.7])
page.add(label, row=1, column=1, width=6, height=2)
page.add(button, row=3, column=1, width=6, height=3)

clicks = [0]

def on_click(*args, **kwargs):
    clicks[0] += 1
    label.updateConfig(text=f'Clicks: {clicks[0]}')

button.callbacks.click.register(on_click)

gui.start()
while True:
    time.sleep(1)
```

Things to know:

- **`host`** is the address the page is served on. `getHostIP()` gives the address of this computer in the
  local network, so other devices can open the page. Use `'localhost'` to keep it to this computer.
- **`run_js=True`** serves the page. Without it only the websocket server runs.
- **`page.add(widget, row, column, width, height)`** places a widget. Rows and columns start at 1. Leave out
  `row` and `column` and the widget takes the next free place.
- **Ids** have to be unique among the children of one parent; they form the path of a widget, such as
  `:demo:/categories/main/home/button`.
- **Your program keeps running.** `gui.start()` returns at once; the loop at the end is yours, and it is
  where you would read sensors and set values.

## Setting values from Python

Most widgets have a `value` you can assign, and everything else changes with `updateConfig`:

```python
number.value = 3.14
slider.value = 40
button.updateConfig(text='Stop', color=[0.5, 0.15, 0.15])
gui.print('written to the terminal of the page', color=[0.6, 0.85, 0.65])
```

## Ending the program

Ctrl-C (or SIGTERM, the stop button of PyCharm, and Ctrl-Break on Windows) closes the GUI cleanly: its servers stop and the ports are
free again for the next start. Your own clean-up can run at the same moment:

```python
from bilbolab_gui.utils.exit import register_exit_callback

register_exit_callback(robot.stop, priority=10)      # a higher priority runs earlier
```

All registered functions run once, highest priority first, then the program ends. Each one has 3 seconds, all
together 10; an error or a timeout is printed, and the next function still runs. They also run when the program
ends normally.

If your program sets its own handler for Ctrl-C (`signal.signal(signal.SIGINT, ...)`), it is left in place
and a warning says so; call `run_exit_callbacks()` from `bilbolab_gui.utils.exit` in your handler to close the
GUI as well. BilboLab's `core.utils.exit` is the same module and shares the same list, so callbacks registered
with either one run together, in the order of their priorities.

## Ports

| Port | For |
|---|---|
| 8400 | the page |
| 8098 | websocket of the desktop GUI |
| 8595 | websocket of the phone and tablet app |

They are set in `bilbolab_gui/settings.py`. Plots, the map and the 3D scene open further websockets of their
own. Only one program can use a port at a time: the error "Address already in use" means another GUI is still
running.

## Next

- [Pages and categories](Pages-and-Categories.md): the parts of the GUI, page grids, the bottom areas and
  the emergency button
- [Widgets](Widgets.md): what there is to put on a page
- [Layout](Layout.md): arranging them
- [Callbacks, events and bindings](Callbacks-and-Bindings.md): connecting them to your program
- [Layout files and the editor](Layout-Editor.md): drawing a GUI instead of writing it
