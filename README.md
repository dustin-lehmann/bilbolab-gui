<p align="center">
  <img src="bilbolab_gui/lib/assets/bilbolab_logo.png" alt="BILBOLab" width="380">
</p>

<h1 align="center">bilbolab-gui</h1>

<p align="center">
  A web GUI for robots, experiments and lab setups, written and driven entirely from Python.
</p>

![The showcase: a robot plans and drives a path on a map, the same world in 3D, live plots and widgets](docs/images/demo.gif)

You describe pages in Python: widgets on a grid, callbacks for what the person does, values you set from your
own loop. The package serves the page, keeps the browser in sync over a websocket, and works on a desktop,
a tablet or a phone. There is no JavaScript to write and, for using it, none to install.

It grew out of [BilboLab](https://github.com/dustin-lehmann/bilbolab), the software of a fleet of two-wheeled
balancing robots, where it runs the operator consoles and the experiments.

```python
import time
from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.widgets import Button, SliderWidget, DigitalNumberWidget

gui = GUI(id='hello', host=getHostIP(), run_js=True)
category = Category(id='main', name='Main')
gui.addCategory(category)
page = Page(id='home', name='Home')
category.addPage(page)

button = Button(widget_id='hello', text='Say hello')
speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, value=40,
                     continuousUpdates=True)
number = DigitalNumberWidget(widget_id='doubled', title='Twice the speed', value=80, min_value=0, max_value=200)
page.add(button, row=1, column=1, width=8, height=3)
page.add(speed, row=1, column=9, width=14, height=3)
page.add(number, row=1, column=23, width=8, height=3)

button.callbacks.click.register(lambda *a, **kw: gui.print('Hello from Python'))
speed.callbacks.value_changed.register(lambda value, *a, **kw: setattr(number, 'value', 2 * float(value)))

gui.start()          # prints the address to open
while True:
    time.sleep(1)
```

## Install

Python 3.10 or newer.

```bash
pip install git+https://github.com/dustin-lehmann/bilbolab-gui.git
```

That is all for using it: the front end comes built with the package. To run the examples, clone the
repository instead:

```bash
git clone https://github.com/dustin-lehmann/bilbolab-gui.git
cd bilbolab-gui
pip install -e .
python -m examples.showcase.showcase_example
```

Optional extras: `pip install "bilbolab-gui[plots]"` for matplotlib figures in the image widget,
`[camera]` for the camera widget, `[terminal]` for the shell-terminal widget, `[all]` for everything.

## What is in it

| | |
|---|---|
| **Widgets** | buttons (plain, multi-state, confirm), sliders, rotary dial, select, checkbox, text and number input, joystick, digital numbers with units and trends, status lists, indicators, battery, progress, clock, images, tables with editable cells, parameter table from a dataclass, log viewer, timeline, state machine |
| **Layout** | a grid on every page, and `Grid`, `Stack`, `Tabs`, `Collapsible` nodes that nest in each other |
| **Plots, map, 3D** | scrolling realtime plot, line plot, a 2D map with agents and shapes that reports clicks, a 3D scene (BabylonJS) |
| **Layout editor** | draw a GUI in the browser (`python -m bilbolab_gui.design edit my.gui.yaml`); it writes a layout file and a Python program with a function per widget to fill in |
| **Python connection** | callbacks for each event, events a program can wait for and combine (`button.events.click.wait()`), and `widget.bind(obj, 'attribute')` to keep a widget and a value in sync |
| **Terminal** | a command line in the page for your own commands, with nested command sets, help and a command browser |
| **Phone and tablet** | a second page for touch: folders of pages, portrait layout, and the same commands as a list to tap |
| **Looks** | dark, light and classic; `?theme=modern`, `light` or `legacy` |

![A map with a planned path, the robot following it](docs/images/showcase-mission.jpg)

![3D scene with a joystick](docs/images/showcase-drive.jpg)

| | |
|---|---|
| ![Displays](docs/images/widgets-displays.jpg) | ![Plots](docs/images/widgets-plots.jpg) |
| ![Tuning page: parameter table, plot, timeline, log](docs/images/showcase-tuning.jpg) | ![Buttons](docs/images/widgets-buttons.jpg) |

### On a phone

The same Python process can serve a touch page (`App` instead of `GUI`). Commands of your command line show
up as a list to tap; a command with arguments gets a form built from its argument definitions.

![The app on a phone: a folder, the command form, and landscape in the light look](docs/images/app.jpg)

## A short tour

**Layout.** A page is a grid of 50 columns and 18 rows. Layout nodes are widgets too, so they go on the grid
and take children:

```python
from bilbolab_gui.layout import Stack, Tabs, Collapsible, Grid

side = Stack('side', direction='vertical', gap=6)
page.add(side, row=1, column=39, width=12, height=18)
side.add(Collapsible('drive_box', title='Drive', child=drive_grid), size=220)   # fixed height
side.add(log_text, grow=1)                                                       # takes the rest

views = Tabs('views')
views.add(plot, title='Telemetry')
views.add(map_widget, title='Map')
page.add(views, row=1, column=1, width=38, height=18)
```

**Callbacks and bindings.** Events arrive as callbacks. For values that simply mirror something in your
program, bind them:

```python
gain_slider.bind(controller.settings, 'gain')                         # both directions
speed_number.bind(robot, 'speed', direction='to_widget', rate=10)     # show only, checked 10 times a second
```

**Events.** Every callback is also an event that a program can wait for, so a procedure reads from top to
bottom:

```python
from bilbolab_gui.events import wait_for_events, OR, TIMEOUT

start.events.click.wait()                                                    # until Start is pressed
value, _ = speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80, timeout=20)
_, match = wait_for_events(OR(confirm.events.click, abort.events.click))     # whichever comes first
```

**A settings table from a dataclass.**

```python
@dataclasses.dataclass
class Settings:
    max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s'})
    shorten: bool = True

table = ParameterTable('settings', settings_object, title='Robot', show_title=True)
page.add(table, row=1, column=1, width=14, height=8)
```

**Your own commands**, typed on the desktop and tapped on the phone:

```python
from bilbolab_gui.cli import CLI, CommandSet, Command, CommandArgument

root = CommandSet(name='root')
mission = CommandSet(name='mission', description='Where to drive')
mission.addCommand(Command(name='goto', function=go_to, description='Drive to a point', arguments=[
    CommandArgument(name='x', type=float, description='x in metres'),
    CommandArgument(name='y', type=float, description='y in metres')]))
root.addChild(mission)

cli = CLI(id='cli', root=root)
gui.cli_terminal.setCLI(cli)     # desktop: mission goto -x 1.5 -y 1
app.setCLI(cli)                  # phone: tap mission, goto, fill in two numbers, Run
```

## Examples

Run any of them from the root of the repository with `python -m examples.<folder>.<file>`.

| Example | What it shows |
|---|---|
| `getting_started.hello` | button, slider, number: the code above |
| `custom_widget.custom_widget_example` | a widget and a 3D object of your own, and your own logo |
| `getting_started.structure_example` | categories and sub-categories, a page with its own grid, the bottom areas, the emergency button |
| `showcase.showcase_example` | the headline demo: a simulated robot with path planning on a map, joystick driving in 3D, a tuning page, and one page per kind of widget |
| `app.app_example` | the phone and tablet app, with commands to tap |
| `buttons`, `inputs`, `data_display`, `tables`, `media` | each kind of widget in depth |
| `layout.nodes_example`, `layout.layout_example` | layout nodes; frames, nested grids and pages inside a page |
| `plots.realtime_plots_example`, `map.map_example` | plots and the map |
| `babylon.babylon_example`, `babylon.robot_arm_example` | 3D scenes |
| `cli.cli_example` | the terminal and command sets |
| `events.events_example` | a procedure that waits for the person at each step |
| `popups_and_notifications.popups_example` | popups and callouts |
| `experiment_designer.experiment_designer_example` | the experiment designer with an example robot's actions and templates, and the experiment viewer |
| `advanced.maze_robot_example` | a robot exploring a maze, drawn live on a map |

## Documentation

The [wiki](https://github.com/dustin-lehmann/bilbolab-gui/wiki) has a page per topic; the same pages are in
[`docs/`](docs).

- [Getting started](docs/Getting-Started.md)
- [Pages and categories](docs/Pages-and-Categories.md): the parts of the GUI, page grids, bottom areas, the emergency button
- [Widgets](docs/Widgets.md)
- [Your own widgets](docs/Your-Own-Widgets.md): widgets and 3D objects of your own, your logo, building the front end
- [Widget reference](docs/Widget-Reference.md): every widget with all options, defaults, callbacks and an animation
- [Layout](docs/Layout.md)
- [Callbacks, events and bindings](docs/Callbacks-and-Bindings.md)
- [Layout files and the editor](docs/Layout-Editor.md): draw a GUI in the browser, get a Python program to fill in
- [Terminal and commands](docs/Terminal-and-Commands.md)
- [Phone and tablet app](docs/Phone-and-Tablet-App.md)
- [Plots, map and 3D](docs/Plots-Map-and-3D.md)
- [Looks](docs/Looks.md)
- [Working on the framework](docs/Development.md)

## How it works

Your Python process holds the pages as objects. `GUI.start()` opens a websocket server and serves the page;
the browser builds the widgets from what Python sends and reports events back. Plots, the map and the 3D
scene open their own websockets for their data. The default ports are 8400 (page), 8098 (desktop websocket)
and 8595 (app websocket), so one GUI per machine unless you change them in `bilbolab_gui/settings.py`.

## Status

Version 0.1. The code runs the operator consoles in BilboLab, and it is young as a package of its own: names
may still change. It has been tried on macOS with Chrome and on an iPhone; other systems should work but are
less tested. Reports and fixes are welcome.

## License

[MIT](LICENSE). The seven-segment font is DSEG by Keshikan, under the SIL Open Font License.
