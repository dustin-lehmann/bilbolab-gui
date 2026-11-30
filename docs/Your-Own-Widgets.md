# Your own widgets and 3D objects

When none of the [widgets](Widget-Reference.md) fits, you can write your own, and the same goes for objects in
the 3D scene. They live in your project, not in the package, and the package is not changed for them.

![A gauge widget and a beacon in the 3D scene, both from a project, with the project's logo](images/custom-widget.png)

The picture shows the example in `examples/custom_widget/`: a gauge widget and a pulsing beacon in the 3D
scene, both defined in the example's own files, and the example's own logo in the top left corner.

## How it fits together

A widget has two halves with the same type name:

```mermaid
flowchart LR
    P["<b>Python class</b><br/>derived from Widget<br/>type = 'example_gauge'"]
    J["<b>JavaScript class</b><br/>derived from Widget<br/>registerWidget('example_gauge', ...)"]
    P -- "configuration when built<br/>sendUpdate(data) → update(data)<br/>updateConfig(...) → updateConfig(config)" --> J
    J -- "callbacks.get('event').call(...)<br/>→ handleEvent(message)" --> P
```

The Python class is what your program uses: it holds the options and the value, and it receives what the person
does. The JavaScript class draws the widget in the browser. The browser finds the JavaScript class by the type
name, so both halves must use the same one.

The JavaScript half has to be bundled with the front end. The package ships a front end that is already built,
so there are two ways to add your files:

| | Development | Self-contained |
|---|---|---|
| How | `GUI(..., frontend_extensions=['frontend/index.js'])` | build once with `python -m bilbolab_gui.frontend build`, then `GUI(..., frontend='frontend_dist')` |
| What runs | the Vite development server with your files | a small web server in Python, serving the built folder |
| After a change in your JavaScript | reload the page | build again |
| Needs Node.js | yes | only to build, not where the program runs |
| Use it | while writing the widgets | on the robot, the Raspberry Pi, or for anyone who just runs your program |

## The Python half

```python
import dataclasses
from typing import Any

from bilbolab_gui.widgets import Widget, WidgetConfig, Widget_Callbacks, callback_definition, CallbackContainer


@dataclasses.dataclass
class GaugeConfig(WidgetConfig):          # the options; sent to the browser as they are
    title: str = ''
    min_value: float = 0
    max_value: float = 100
    unit: str = ''
    color: Any = dataclasses.field(default_factory=lambda: [0.3, 0.65, 0.95])


@callback_definition
class GaugeCallbacks(Widget_Callbacks):
    clicked: CallbackContainer            # clicked(value)


class Gauge(Widget):
    type = 'example_gauge'                # the name the JavaScript class is registered under

    def __init__(self, widget_id=None, value=0, **kwargs):
        super().__init__(widget_id, **kwargs)
        self.config = GaugeConfig.from_kwargs(kwargs, owner=self)
        self.callbacks = GaugeCallbacks()
        self._value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        self._value = value
        self.sendUpdate({'value': value})          # → update(data) in the browser

    def getConfiguration(self):                    # what the browser gets when it builds the widget
        return {**self.config, 'value': self._value}

    def handleEvent(self, message, sender=None):   # what the browser sends
        if message.get('event') == 'gauge_click':
            self.callbacks.clicked.call(self._value)
```

Deriving the options from `WidgetConfig` gives the widget the [common options](widgets/Common-Options.md)
(border, tooltip, disabled, ...), and `updateConfig(title='...')` works without more code. Unknown options are
reported when the widget is created.

## The JavaScript half

```javascript
import {Widget, registerWidget, getColor} from 'bilbolab-gui';

class Gauge extends Widget {
    constructor(id, config = {}) {
        super(id, config);
        this.configuration = {title: '', min_value: 0, max_value: 100, value: 0, unit: '',
                              color: [0.3, 0.65, 0.95], ...this.configuration};
        this.element = this.initializeElement();
        this.configureElement(this.element);
        this.assignListeners(this.element);
    }

    initializeElement() {                  // build the element once
        const element = document.createElement('div');
        element.id = this.id;
        element.classList.add('widget', 'highlightable', 'example-gauge');
        element.innerHTML = '<svg viewBox="0 0 120 84">...</svg>';
        return element;
    }

    getElement() {
        return this.element;
    }

    configureElement(element) {            // apply the configuration; also after updateConfig
        super.configureElement(element);
        this.element.querySelector('.bar').style.stroke = getColor(this.configuration.color);
        this.draw();
    }

    assignListeners(element) {
        super.assignListeners(element);
        element.addEventListener('click', () => this.callbacks.get('event').call({
            id: this.id, event: 'gauge_click', data: {value: this.configuration.value},
        }));
    }

    update(data) {                         // sendUpdate(...) from Python
        this.configuration.value = data.value;
        this.draw();
    }

    updateConfig(config) {                 // updateConfig(...) from Python
        this.configuration = {...this.configuration, ...config};
        this.configureElement(this.element);
    }

    draw() { /* ... */ }
}

registerWidget('example_gauge', Gauge);
```

The whole file, with the drawing and the styles, is `examples/custom_widget/frontend/gauge.js`.

Things to keep:

- Call `super.configureElement(element)` and `super.assignListeners(element)`. They apply the common options,
  the context menu, the tooltip and the resizing.
- `resize()` is called when the widget's cell changes size; override it if the drawing depends on the size.
- Your styles can live in the JavaScript file (a `<style>` element, as in the example) or in a `.css` file that
  you import there.

## 3D objects

They work the same way, with `BabylonObject` on both sides and `registerBabylonObject`:

```python
from bilbolab_gui.scene3d import BabylonObject

class Beacon(BabylonObject):
    type = 'example_beacon'

    def __init__(self, object_id, x=0, y=0, color=(1.0, 0.8, 0.1), **kwargs):
        super().__init__(object_id, **kwargs)
        self.config.update({'color': list(color)})
        self.x, self.y, self.active = x, y, True

    def set(self, x=None, y=None, active=None):
        ...                                  # store what changed, then:
        self.update()                        # sends getData() → update(data) in the browser

    def getConfig(self):                     # this.config in the browser
        return {**self.config}

    def getData(self):                       # this.data in the browser, and update(data) afterwards
        return {'x': self.x, 'y': self.y, 'active': self.active}
```

```javascript
import {BabylonObject, registerBabylonObject, getBabylonColor3} from 'bilbolab-gui';
import {MeshBuilder, StandardMaterial} from '@babylonjs/core';

class Beacon extends BabylonObject {
    constructor(id, babylon, payload = {}) {
        super(id, babylon, payload);
        this.config = {color: [1.0, 0.8, 0.1], ...this.config};
        this.data = {x: 0, y: 0, active: true, ...this.data};
        this.buildObject();
    }

    buildObject() {
        // meshes hang on this.root, which carries the position; in Babylon, y points up
        this.light = MeshBuilder.CreateSphere(`${this.id}_light`, {diameter: 0.08}, this.scene);
        this.light.parent = this.root;
        ...
        this.onBuilt();                      // after this, setPosition() works
        this.update(this.data);
    }

    update(data) {
        this.data = {...this.data, ...data};
        this.setPosition([this.data.x, this.data.y, 0]);     // x, y, z of the testbed (z up)
    }

    delete() { /* dispose the meshes and materials */ }
}

registerBabylonObject('example_beacon', Beacon);
```

Add it to a scene like any other object: `scene.addObject(Beacon('beacon_a', x=-1.0, y=0.6))`. The whole file is
`examples/custom_widget/frontend/beacon.js`.

## The entry file

One JavaScript file imports all of your files; it is the one you name in Python:

```javascript
// frontend/index.js
import './gauge.js';
import './beacon.js';
```

Several entry files are fine too (`frontend_extensions=['a.js', 'b.js']`), and a folder stands for the
`index.js` in it.

### What `'bilbolab-gui'` offers

| Name | What it is |
|---|---|
| `Widget` | base class of all widgets |
| `registerWidget(type, cls)` | makes a widget class known under a type name |
| `ButtonWidget`, `DigitalNumberWidget`, `TextWidget` | widgets to derive from, to change a detail |
| `getColor(color)` | turns `[r, g, b]` / `[r, g, b, a]` (0 to 1) or a CSS string into a CSS colour |
| `getFittingFontSizeSingleContainer(...)` | the font size at which a text fits its box |
| `BabylonObject` | base class of all 3D objects |
| `registerBabylonObject(type, cls)` | makes a 3D object class known under a type name |
| `coordinatesToBabylon(xyz)` | testbed coordinates (z up) to Babylon's (y up) |
| `getBabylonColor3(color)`, `getBabylonColor(color)` | colours for Babylon materials |
| `loadTexture(file)` | a texture from the package's assets |

These names stay; other modules of the package can change between versions, so import from `'bilbolab-gui'`.
Libraries the front end uses (`@babylonjs/core`, `chart.js`, ...) can be imported by their names as well; you
get the same copy the front end uses.

## Development: the Vite server

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, frontend_extensions=['frontend/index.js'])
```

`gui.start()` starts the Vite development server with your files instead of the built front end. Change a
JavaScript file and reload the page to see it. Errors in your JavaScript show in the browser's console (F12)
and, for syntax errors, on the page.

This needs [Node.js](https://nodejs.org) (version 18 or newer). The first start installs the front end's
JavaScript libraries, which takes a minute:

- in a clone of the repository, after `npm install` in `bilbolab_gui/`, the package folder is used;
- with the package installed by pip, the front-end sources are copied to `~/.cache/bilbolab-gui/frontend` and
  the libraries are installed there, once per version of the package. Nothing is written into the installed
  package. `BILBOLAB_GUI_WORKDIR` sets another folder.

`python -m bilbolab_gui.frontend setup` does that installation in advance, for example before going offline.

## Self-contained: build once, run anywhere

```bash
python -m bilbolab_gui.frontend build frontend/index.js --out frontend_dist
```

`frontend_dist` is then a complete front end with your widgets in it. Serve it with

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, frontend='frontend_dist')
```

Copy the folder along with your program: where it runs, only Python is needed, as with the front end that
comes with the package. `App(..., frontend='frontend_dist')` does the same for the [phone and tablet
app](Phone-and-Tablet-App.md); one build serves both.

Build again when your JavaScript changed, and when you update bilbolab-gui: the built folder contains the front
end of the version it was built with. `frontend_dist/bilbolab-gui-frontend.json` records that version and
when it was built.

## Your own logo

The logo in the top left corner, on the phone app and on the start page can be your project's:

```python
gui = GUI(id='lab', host=getHostIP(), run_js=True, options={'logo_path': 'frontend/logo.svg'})
app = App('lab', host=getHostIP(), logo_path='frontend/logo.svg')
```

PNG, JPG and SVG work. A logo of your own is not a link; BILBOLab's links to this repository. This needs
no build: it works with the front end of the package as well.

## Try it

```bash
python -m examples.custom_widget.custom_widget_example            # development, needs Node.js

python -m bilbolab_gui.frontend build examples/custom_widget/frontend --out examples/custom_widget/frontend_dist
python -m examples.custom_widget.custom_widget_example --built    # self-contained
```

## When something does not show

| What you see | Why |
|---|---|
| An empty cell, and `Object type "..." is not defined` in the browser console | the JavaScript class is not registered under the `type` of the Python class: a typo, or the entry file does not import the file |
| No 3D object, and `Unknown object type: ...` in the console | the same for `registerBabylonObject` |
| A change in your JavaScript does not show | with `frontend=`: build again; with `frontend_extensions=`: reload the page |
| `Building the front end with your own widgets needs Node.js` | install Node.js, or use a front end built on another computer with `frontend=` |
| `Front-end extension not found` | the path is relative to the folder the program is started in; use an absolute path, e.g. from `os.path.dirname(__file__)` |
