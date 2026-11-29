# Phone and tablet app

`App` is the touch version: instead of categories and pages on a large grid it has **folders** of **pages**
on a small grid (6 by 2 cells by default), a bar with home and back, and a terminal.

![The app](images/app.jpg)

```python
import time
from bilbolab_gui import App, Folder, FolderPage, getHostIP
from bilbolab_gui.widgets import Button, SliderWidget

app = App(app_id='app', host=getHostIP(), run_js_app=True)

robot = Folder('robot', name='Robot 1', color=[0.2, 0.35, 0.55])
app.addFolder(robot, row=1, column=1)

start = Button(widget_id='start', text='Start', color=[0.15, 0.45, 0.2])
speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, value=40)
robot.add(start, row=1, column=1, width=2, height=1)
robot.add(speed, row=2, column=1, width=4, height=1)

drive = FolderPage('drive', name='Drive', rows=2, columns=6)     # a second page of the folder
robot.addPage(drive)

app.start()
while True:
    time.sleep(1)
```

Open `http://<address>:8400/app` on the phone, in the same network as the computer.

```bash
python -m examples.app.app_example
```

## What the person gets

- **Folders** open with a tap. The path at the bottom ("Home › Robot 1 · Drive") shows where you are; a tap
  on a part of it goes there.
- **Pages** of a folder change with the dots or a swipe.
- **Portrait and landscape.** In landscape a page is shown as you laid it out. In portrait it becomes half as
  many columns and the widgets flow in reading order at their normal size, so nothing is squeezed.
- **Settings** (the sliders button): dark, light or the original look, and the terminal shown or hidden.
- **iPhone and iPad**: the page keeps clear of the notch and the home indicator, and "Add to Home Screen"
  opens it full screen.

All [widgets](Widgets.md) and [layout nodes](Layout.md) work in the app.

## Commands to tap

Typing commands on a phone is slow, so the app turns your command line into something to tap. Give the app
the same `CLI` object as the desktop GUI:

```python
app.setCLI(cli)
```

The terminal button then opens the commands:

- sets open like folders, and a search field finds a command anywhere;
- a command without arguments runs on a tap;
- a command with arguments opens a form made from its argument definitions: a number pad with − + ± for
  numbers, a switch for flags, a text field where text is needed;
- the form shows the line one would type, so the list also teaches the syntax;
- commands you ran or pinned stay as chips at the top and run again with one tap;
- what a command returns, and any error, is shown at the bottom and in the terminal.

Typing still works: a double tap on the terminal enlarges it and shows an input line.
