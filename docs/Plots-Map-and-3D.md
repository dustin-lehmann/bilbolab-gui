# Plots, map and 3D

## Realtime plot

A plot that scrolls with time. Give it axes and time series, then one value per series whenever you have one.

```python
from bilbolab_gui.plots import RT_Plot_Widget

plot = RT_Plot_Widget(widget_id='motion', plot_config={
    'title': 'Motion', 'x_axis_config': {'window_time': 20}, 'buffer_size': 600})
plot.plot.add_y_axis('speed', config={'label': 'Speed [m/s]', 'side': 'left', 'min': -1.5, 'max': 1.5})
plot.plot.add_y_axis('pitch', config={'label': 'Pitch [deg]', 'side': 'right', 'min': -30, 'max': 30,
                                       'grid': False})
speed = plot.plot.add_timeseries('speed', config={'y_axis': 'speed', 'name': 'speed',
                                                  'color': [0.3, 0.65, 0.95, 1], 'width': 2})
target = plot.plot.add_timeseries('target', config={'y_axis': 'speed', 'name': 'target',
                                                    'color': [0.8, 0.8, 0.8, 0.7], 'line_dash': [6, 4]})
page.add(plot, row=1, column=1, width=24, height=10)

speed.set_value(robot.speed)        # in your loop
target.set_value(robot.target_speed)
```

![Plots](images/widgets-plots.jpg)

## Scope: a realtime plot whose data the user picks

`ScopeWidget` is a realtime plot with a toolbar and a data panel. The application registers named sources; in the
browser the user ticks what to plot, sets a fixed or automatic y range per unit, picks the time window and can pause
the view. Sources with the same unit share a y axis. Only selected sources are sampled.

```python
from bilbolab_gui.widgets import ScopeWidget

scope = ScopeWidget('scope', title='Scope', window=10, rate=25, default=['baro_h'])
scope.add_source('baro_h', lambda: robot.baro_height, name='Height', group='Barometer', unit='m',
                 description='Barometer height above the start point')
scope.add_sources([dict(id=f'motor{i}', getter=lambda i=i: robot.motor(i), name=f'Motor {i}', group='Motors',
                        unit='%') for i in range(4)])   # several at once: one message to the browsers
page.addWidget(scope, row=1, column=1, width=50, height=18)
```

A getter returns a number, or `None` when there is no data (a gap in the line, "no data" in the panel). `label`
sets the legend text (default: `name`). From code: `scope.select([...])`, `scope.set_range('m', -0.5, 2)`.
The selection is shared by all browsers; each browser also stores it in localStorage and applies it again when the
application restarts with its default selection. "Reset" in the panel goes back to `default`.

## Line plot

For a curve that is replaced as a whole, such as the result of an experiment:

```python
from bilbolab_gui.plots import LinePlotWidget

curve = LinePlotWidget(widget_id='curve', title='Step response')
curve.plot.add_y_axis('y', label='Amplitude', min=-1.2, max=1.2)
curve.plot.x_axis.set(min=0, max=10, ticks_mode='auto', label='Time [s]')
series = curve.plot.add_series('response', y_axis='y', width=2, color=[0.3, 0.8, 0.6])
series.set([(0, 0), (1, 0.6), (2, 0.9), (3, 1.0)])
```

A matplotlib figure can be shown with `UpdatableImageWidget.setFromMatplotLib(fig)`.

## Map

A 2D map in metres with objects you move from Python, and clicks reported back.

```python
from bilbolab_gui.map import MapWidget, Agent, Circle, Rectangle, Point, Line

map_widget = MapWidget(widget_id='map', limits={'x': [-2, 2], 'y': [-1.5, 1.5]}, origin=[0, 0], tiles=True,
                       tile_size=0.5, show_grid=True, major_grid_size=1, minor_grid_size=0.5)
the_map = map_widget.map

robot = Agent('robot', x=0, y=0, psi=0, color=[0, 0.7, 0.9, 1], size=0.09, name='Robot', show_trail=True)
the_map.addObject(robot)
the_map.addObject(Circle('pillar', x=1, y=0.5, radius=0.2, color=[0.8, 0.4, 0.2, 0.5]))

robot.update({'x': 0.4, 'y': 0.1, 'psi': 0.3})                       # in your loop
the_map.events.double_click.on(lambda data, *a, **kw: go_to(data['x'], data['y']))
```

Objects: `Point`, `Line`, `Circle`, `Ellipse`, `Rectangle`, `Agent`, `VisionAgent` (an agent with a field of
view), `CoordinateSystem`, and `MapObjectGroup` to show and hide several at once.

![Map](images/showcase-mission.jpg)

## 3D scene

A BabylonJS scene with objects you place and move from Python.

```python
from bilbolab_gui.scene3d import (BabylonWidget, BabylonVisualization, BabylonConfig, BabylonCamera,
                                  CheckeredFloor, Box, Cylinder, PathDrawing, BabylonBilbo)

scene_widget = BabylonWidget(widget_id='scene')
scene = BabylonVisualization(id='babylon', babylon_config={'title': 'Testbed'}, config=BabylonConfig(
    camera=BabylonCamera(name='Default', target=[0, 0, 0], alpha=-1.0, beta=1.0, radius=4.0)))
scene_widget.set_babylon(scene)          # shows the scene in the widget and starts it
page.add(scene_widget, row=1, column=1, width=36, height=18)

scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=8, tiles_y=6))
box = Box('box', color=[0.8, 0.4, 0.25], size={'x': 0.3, 'y': 1.0, 'z': 0.3})
box.setPosition(x=0.5, y=0, z=0.15)
scene.addObject(box)
robot = BabylonBilbo('robot', text='1', color=[0.0, 0.7, 0.9])
scene.addObject(robot)

robot.set_state(x=0.4, y=0.1, theta=0.05, psi=0.3)      # in your loop
scene.callbacks.floor_doubleclick.register(lambda x, y, *a, **kw: go_to(x, y))
```

![3D](images/showcase-drive.jpg)

### Camera, trails and labels

The camera can be moved from Python, for example to follow a robot or to change the view when a phase of
an experiment begins:

```python
scene.set_camera(BabylonCamera(target=[0, 0, 0], alpha=-1.1, beta=0.9, radius=2.7))       # at once
scene.animate_camera(BabylonCamera(target=[0, 0, 0], alpha=-1.57, beta=0.02, radius=2.6),  # top view,
                     duration=1.5, easing='smoothstep')                                   # flown to
scene.center_camera_on(robot)          # follow the robot; scene.stop_following() ends that
scene.add_camera(BabylonCamera(name='Top', target=[0, 0, 0], beta=0.02, radius=2.6))      # a view button

trail = PathDrawing('trail', pathColor=[0.0, 0.7, 0.9, 0.9], pathWidth=0.02)
scene.addObject(trail)
trail.setPoints(last_positions)        # [[x, y], ...]: a line on the floor

scene.set_label('phase', 'Phase 2: drive to the goal', x=0.03, y=0.06)   # text over the scene
```

The animation on the [BabylonWidget](widgets/BabylonWidget.md) page is made with exactly these calls.

`python -m examples.babylon.babylon_example` shows objects, camera presets and markers placed by clicking.

## Your own textures and 3D models

A texture or model is named by its file name; the front end loads it from `textures/` or `models/`. The package
brings a few generic ones. Keep your project's files in a folder of your own and name it:

```
my_project/assets/textures/carpet.png
my_project/assets/models/my_robot.babylon
```

```python
gui = GUI(..., asset_folders=['my_project/assets'])
# or once per process, before the GUI starts:
from bilbolab_gui.assets import add_asset_folder
add_asset_folder('my_project/assets')
```

The environment variable `BILBOLAB_GUI_ASSETS` does the same without code (several folders separated like `PATH`).
Your folders are searched before the package's own files, so a file of the same name replaces a built-in one.
