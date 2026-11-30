# BabylonWidget

![BabylonWidget](../images/widgets/BabylonWidget.gif)

Widget that embeds a BabylonJS 3D scene; the scene itself is a separate BabylonVisualization object with its own WebSocket server, attached with set_babylon().

Category: [Map and 3D](../Widget-Reference.md#map-and-3d)  
Import: `from bilbolab_gui.scene3d import BabylonWidget`

## Example

```python
from bilbolab_gui.scene3d import (BabylonWidget, BabylonVisualization, BabylonCamera, CheckeredFloor, Box,
                                  Cylinder, BabylonBilbo, PathDrawing)

scene = BabylonVisualization(id='arena')
scene_widget = BabylonWidget(widget_id='scene', babylon=scene)   # also starts the scene
page.add(scene_widget, row=1, column=1, width=36, height=18)

scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=6, tiles_y=4))   # 3 x 2 m around (0, 0)
wall = Box('wall_n', color=[0.33, 0.36, 0.42], size={'x': 3.1, 'y': 0.05, 'z': 0.22})
wall.setPosition(x=0, y=1.0, z=0.11)
scene.addObject(wall)
pillar = Cylinder('pillar', color=[0.78, 0.42, 0.25], diameter=0.3, height=0.3)
pillar.setPosition(x=0, y=0, z=0.15)
scene.addObject(pillar)
robot = BabylonBilbo('robot', text='1', color=[0.0, 0.7, 0.9])
scene.addObject(robot)
trail = PathDrawing('trail', pathColor=[0.0, 0.7, 0.9, 0.9], pathWidth=0.02)
scene.addObject(trail)

robot.set_state(x=0.55, y=0.0, theta=0.1, psi=1.57)   # position, pitch and heading
trail.setPoints([[0.55, -0.3], [0.55, 0.0]])             # a line on the floor

# The camera, from Python
scene.animate_camera(BabylonCamera(target=[0, 0, 0], alpha=-1.1, beta=0.9, radius=2.7), duration=2.0)
scene.center_camera_on(robot)                            # follow it; scene.stop_following() ends that
scene.set_label('mode', 'Following robot 1', x=0.03, y=0.06)   # text over the scene
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id (required). |
| `babylon_id` | Id of the BabylonVisualization shown in this widget; must equal the id given to BabylonVisualization, otherwise object lookups and events do not match. Default 'babylon'. |
| `**kwargs` | Common Widget options. |
| `BabylonVisualization(id, host=None, port=9000, config: BabylonConfig = None, babylon_config: dict = None)` | The scene. host None uses this computer's network address (fallback 'localhost'); port is the scene's WebSocket port; babylon_config is a raw dict merged over the config, also used for runtime keys 'title' (default '') and 'cameras' (list of camera dicts shown as view buttons). |
| `BabylonConfig.camera` | Initial camera (BabylonCamera). Default BabylonCamera(). |
| `BabylonConfig.scene` | Fog settings (BabylonScene). Default BabylonScene(). |
| `BabylonConfig.lights` | Light settings (BabylonLights). Default BabylonLights(). |
| `BabylonConfig.ui` | BabylonUI(text_color=[1, 1, 1], font_size=40); no effect found in the code. |
| `BabylonConfig.background_color` | Scene clear color, RGB 0..1. Default [31/255, 32/255, 35/255]. |
| `BabylonConfig.ambient_color` | Scene ambient color. Default [0.5, 0.5, 0.5]. |
| `BabylonConfig.show_coordinate_system` | Draw a coordinate frame at the origin. Default True. |
| `BabylonConfig.coordinate_system_length` | Length of that frame's axes. Default 0.1. |
| `BabylonCamera.name` | Label of the camera button (add_camera). Default 'Camera'. |
| `BabylonCamera.target` | Point [x, y, z] the arc-rotate camera looks at. Default [0, 0, 0]. |
| `BabylonCamera.alpha` | Horizontal orbit angle in rad. Default radians(-18). |
| `BabylonCamera.beta` | Vertical angle from the up axis in rad. Default radians(70). |
| `BabylonCamera.radius` | Distance from the target. Default 3.5 (a warning is issued if it exceeds radius_upper_limit). |
| `BabylonCamera.fov` | Field of view in rad. Default radians(65). |
| `BabylonCamera.radius_lower_limit / radius_upper_limit` | Zoom limits for the camera distance. Default 0.5 / 10.0. |
| `BabylonScene.add_fog` | Enable fog. Default True. |
| `BabylonScene.fog_color` | Fog color. Default [31/255, 32/255, 35/255]. |
| `BabylonScene.fog_density` | Fog density (at the reference radius when auto-scaled). Default 0.08. |
| `BabylonScene.fog_mode` | 'exp2', 'exp' or 'linear'. Default 'exp2'. |
| `BabylonScene.fog_auto_scale` | Scale the density with the camera radius so the fog looks the same at every zoom. Default True. |
| `BabylonScene.fog_reference_radius` | Radius at which fog_density applies; 0 uses the camera's initial radius. Default 0. |
| `BabylonLights.hemispheric_direction / hemispheric_intensity / hemispheric_ground_color` | Hemispheric light: direction [2, -1, 0], intensity 0.5, ground color [0, 0, 0]. |
| `BabylonLights.directional_direction / directional_position / directional_intensity` | Main directional light: direction [-1, -1, -1], position [1, 1, 10], intensity 1.1. |
| `BabylonLights.directional_shadows / directional_shadow_darkness` | Shadows from the main light (True) and their darkness (0.4). |
| `BabylonLights.directional2_direction / directional2_position / directional2_intensity` | Second directional light: direction [1, -1, -1], position [1, -1, 10], intensity 0.4. |
| `BabylonLights.directional2_shadows / directional2_shadow_darkness` | Shadows from the second light (False) and their darkness (0.4). |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `babylon_id` | `'babylon'` | Id of the BabylonVisualization rendered in the widget. Default 'babylon'. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `babylon.callbacks.client_loaded / object_event / recording_saved` | Declared but never called in the code. | - |
| `babylon.callbacks.dropdown_select` | An entry of the dropdown overlay is chosen. | selected (str, the item key). |
| `babylon.callbacks.floor_doubleclick` | Double click on any picked surface. | x, y (floats, world coordinates of the picked point). |
| `babylon.callbacks.floor_middleclick` | Middle click on the canvas. | x, y (floats). |
| `babylon.callbacks.floor_rightclick` | Right click on the canvas. | x, y (floats). |
| `babylon.callbacks.new_client / client_disconnected` | A browser connects to or disconnects from the scene server. | client. |
| `babylon.callbacks.object_click` | A scene object is clicked. | object_id (str, the id as known in the browser). |
| `babylon.callbacks.recording_started / recording_stopped` | The browser reports that recording started / stopped. | filename (str) / none. |
| `first_built` | Once, when a browser shows the widget for the first time (it is built while visible). | No arguments. |

## Methods and properties

| | |
|---|---|
| `widget.set_babylon(babylon: BabylonVisualization)` | Attach the scene; its payload (config, objects, WebSocket address) is sent with the widget. |
| `widget.start_recording(filename='babylonjs.webm', fps=60, bitrate=12_000_000, save_path=None, overlay=False, upscale=1.0) / stop_recording() / is_recording` | Record the canvas as WebM; with save_path the file is sent back and written on the Python side, otherwise the browser downloads it. |
| `babylon.start()` | Start the scene's WebSocket server and its 20 Hz update thread (Ts = 0.05 s). |
| `babylon.close()` | Tell browsers to close and stop the server. |
| `babylon.addObject(obj: BabylonObject)` | Add a 3D object (Box, CheckeredFloor, ...); raises ValueError if the id exists. |
| `babylon.removeObject(object \| id)` | Remove an object. |
| `babylon.add_camera(camera: BabylonCamera)` | Add a named camera view button to the UI. |
| `babylon.set_camera(camera: BabylonCamera)` | Jump to a camera pose immediately. |
| `babylon.animate_camera(end: BabylonCamera, duration=2.0, start=None, easing='smoothstep')` | Move the camera smoothly; easing 'linear', 'smoothstep', 'ease_in' or 'ease_out'. |
| `babylon.center_camera_on(obj)` | Make the camera follow an object (object or id string). |
| `babylon.stop_following()` | Stop following. |
| `babylon.set_title(text: str)` | Set the title text in the top bar overlay. |
| `babylon.set_label(label_id, text, *, x=None, y=None, font_size=None, color=None, background=None)` | Create or update an overlay label (x, y in 0..1 of the view; empty text hides it). |
| `babylon.remove_label(label_id)` | Remove an overlay label. |
| `babylon.set_dropdown(items: list[dict], selected=None) / update_dropdown_selection(selected)` | Show a dropdown overlay of {'key', 'label'} items, or change its selection. |
| `object.update() / updateConfig() / setConfig(key, value) / function(name, **kwargs)` | Push data, config or a frontend function call for one object; pollable objects are also polled automatically every cycle. |
| `object.visible(bool) / dim(bool) / highlight(bool) / set_visible(bool)` | Change visibility or emphasis of one object (on a group: all members). |

## Good to know

- set_babylon(scene), or BabylonWidget(..., babylon=scene), starts the scene's server unless it already runs.
- The scene uses its own WebSocket port (default 9000), which must be free and reachable from the browser in addition to the GUI port.
- The widget follows the scene's id; babylon_id only matters if you never call set_babylon().

---
Source: `bilbolab_gui/lib/objects/python/babylon_widget.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
