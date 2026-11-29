# MapWidget

![MapWidget](../images/widgets/MapWidget.gif)

2D canvas map in world coordinates (metres) with tiles, grid, zoom and pan, on which Python places and moves map objects; it runs its own WebSocket server.

Category: [Map and 3D](../Widget-Reference.md#map-and-3d)  
Import: `from bilbolab_gui.map import MapWidget`

## Example

```python
from bilbolab_gui.map import MapWidget, Agent, Circle

map_widget = MapWidget(widget_id='map', limits={'x': [-2, 2], 'y': [-1.5, 1.5]}, tiles=True, tile_size=0.5)
the_map = map_widget.map
robot = Agent('robot', x=0, y=0, psi=0, color=[0, 0.7, 0.9, 1], size=0.09, name='Robot', show_trail=True)
the_map.addObject(robot)
the_map.addObject(Circle('pillar', x=1, y=0.5, radius=0.2, color=[0.8, 0.4, 0.2, 0.5]))
page.add(map_widget, row=1, column=1, width=30, height=18)
robot.update({'x': 0.4, 'y': 0.1, 'psi': 0.3})                       # in your loop
the_map.events.double_click.on(lambda data, *args, **kwargs: go_to(data['x'], data['y']))
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id (required). The map is named '<widget_id>_map'. |
| `server_port` | Port of the map's WebSocket server. Default 8700; if it is in use the next ports are tried, up to 20 attempts. |
| `**kwargs` | MapConfig keys below (also handed to the Widget base). Unknown keys are reported as undeclared. |
| `limits` | Map extent as {'x': [xmin, xmax], 'y': [ymin, ymax]} in world units; an axis left out keeps its default. Default {'x': [0, 3], 'y': [0, 3]}. |
| `origin` | World point [x, y] where the coordinate system is drawn and the grid lines are anchored. Default [0, 0]. |
| `rotation` | View rotation in degrees; only 0, 90, 180 or 270 are accepted (other values throw in the browser). Default 0. |
| `coordinate_system_size` | Length of the origin axes in world units. Default 0.5. |
| `coordinate_system_alpha` | Opacity of the origin axes. Default 0.9. |
| `coordinate_system_width` | Line width of the origin axes in px. Default 3. |
| `map_border_width` | Width of the map rectangle border in px. Default 1. |
| `map_border_color` | Map border color, RGBA 0..1. Default [1, 1, 1, 1]. |
| `map_border_radius` | Corner radius of the map rectangle in world units. Default 0.1. |
| `map_color` | Fill color of the map rectangle. Default [1, 1, 1, 0]. |
| `background_color` | Canvas color outside the map rectangle. Default [0, 0, 0, 0]. |
| `show_grid` | Draw major and minor grid lines. Default False. |
| `show_grid_coordinates` | Label the grid lines with coordinates. Default True. |
| `adaptive_grid` | No effect found in the code. Default False. |
| `major_grid_size` | Spacing of major grid lines in world units. Default 1. |
| `minor_grid_size` | Spacing of minor grid lines in world units. Default 0.5. |
| `major_grid_width / minor_grid_width` | Grid line widths in px. Default 1 / 1. |
| `major_grid_style / minor_grid_style` | 'solid', 'dashed' or 'dotted'. Default 'solid' / 'dotted'. |
| `major_grid_color / minor_grid_color` | Grid colors, RGBA 0..1. Default [0.5, 0.5, 0.5, 0.4] for both. |
| `tiles` | Draw a checkerboard of tiles over the map. Default True. |
| `tile_size` | Tile edge length in world units. Default 0.5. |
| `tile_colors` | Two alternating tile colors (RGBA 0..1). Default [[0.3, 0.3, 0.3, 1], [0.11, 0.106, 0.169, 0.6]]. |
| `tile_border_width` | Tile border width in px. Default 1. |
| `tile_border_color` | Tile border color. Default [0, 0, 0, 1]. |
| `show_tile_coordinates` | Label tiles with indices on the tick bars. Default True. |
| `ticks_color` | Color of the tick labels. Default [1, 1, 1, 1]. |
| `ticks_bar_color` | No effect found in the code (default [0, 0, 0, 0.4]). |
| `ticks_bar_size_px` | Thickness of the left and bottom label bars in px. Default 22. |
| `ticks_padding_px` | Inner padding of the label text in px. Default 4. |
| `min_label_px` | Minimum spacing between labels in px. Default 20. |
| `allow_zoom` | Allow zooming with wheel and pinch. Default True. |
| `allow_drag` | Allow panning by dragging. Default True. |
| `allow_rotate` | No effect found in the code (user rotation is not implemented). Default False. |
| `initial_display_center` | World point [x, y] shown in the centre at start. Default [1.5, 1.5]. |
| `initial_display_zoom` | Initial zoom factor; 1 fits the whole map into the widget. Default 0.75. |
| `zoom_limits` | [min, max] zoom factors, read only by the frontend (default [0.75, 3] there); not declared in MapConfig, so passing it logs a warning but it is forwarded. |
| `enable_overlay` | No effect found in the code. Default True. |
| `overlay_type` | Layout of the objects overlay panel: 'side' (side panel) or anything else, e.g. 'full' (full overlay). Default 'side'. |
| `fps` | Redraw rate of the canvas in frames per second. Default 30. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `limits` | `{"x": [-2, 2], "y": [-1.5, 1.5]}` | Map extent {'x': [xmin, xmax], 'y': [ymin, ymax]}; a partial dict keeps the other axis at its default [0, 3]. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | — | — |
| `map.events.click` | Left click on the map. | Event data {'x': float, 'y': float} in world coordinates. |
| `map.events.double_click` | Double click, or double tap on touch screens. | {'x', 'y'} in world coordinates. |
| `map.events.long_press` | Touch held for 500 ms without moving. | {'x', 'y'} in world coordinates. |
| `map.events.middle_click` | Middle mouse button click. | {'x', 'y'} in world coordinates. |
| `map.events.right_click` | Right click (context menu) on the canvas. | {'x', 'y'} in world coordinates. |

## Methods and properties

| | |
|---|---|
| `map.addObject(object: MapObject) -> MapObject \| None` | Add an object at the top level; returns None (with a warning) if the id exists. |
| `map.removeObject(object: MapObject)` | Remove an object; objects inside a group are removed from their group. |
| `map.addGroup(group: MapObjectGroup) -> MapObjectGroup \| None` | Add a group of objects. |
| `map.removeGroup(group: MapObjectGroup)` | Remove a group. |
| `map.clear()` | Remove all objects and groups. |
| `map.getObjectByUID(uid) ` | Find a group or object by '<map id>/<group>/<object>'. |
| `group.addObject(obj) / removeObject(obj) / addGroup(group) / removeGroup(group)` | Build nested groups. |
| `object.update(data: dict = None, **kwargs)` | Change data keys (e.g. x, y, psi); updates are batched and sent at 20 Hz. |
| `object.updateConfig(**kwargs)` | Change config keys (color, size, visible, ...); also batched at 20 Hz. |
| `object.highlight(bool) / dim(bool) / visible(bool)` | Shortcuts that set the config key and send it; also available on groups. |
| `Point(id, x=0, y=0, **config)` | Marker. Config: size (0.05), size_mode ('meter' \| 'pixel'), color, border_width (1 px), border_color, shape ('circle' \| 'square' \| 'triangle' \| 'diamond'). |
| `Line(id, start, end, **config)` | Line between two objects (MapObject or uid string; the objects must already be added). Config: color, width (2 px), style ('solid' \| 'dashed' \| 'dotted', default 'dashed'), dash_px [6, 4], dot_px [2, 3], label_px (12), label_offset_px (8), layer (2). |
| `Circle(id, x=0, y=0, radius=1, **config)` | Circle in world units. Config: color (fill), border_color, border_width (1 px), label_px, layer (1), opacity (1); show_name default False. |
| `Ellipse(id, x=0, y=0, rx=1.0, ry=0.5, psi=0.0, **config)` | Ellipse with rotation psi in rad (CCW). Config like Circle. |
| `Rectangle(id, x=0, y=0, width=1, height=1, psi=0, **config)` | Rotated rectangle. Config: color, border_color, border_width, label_px, layer (1). |
| `Agent(id, x=0, y=0, psi=0, **config)` | Robot marker with heading arrow. Config: size (0.05), size_mode, color, border_color, border_width, arrow_length (0.2), arrow_length_mode ('meter'), arrow_width (0.02), arrow_width_mode, arrow_color ('inherit' or RGBA), highlight_margin_px (4), label_px (12), layer (4). |
| `VisionAgent(id, x=0, y=0, psi=0, **config)` | Agent with a field-of-view cone. Extra config: fov (pi/2 rad), vision_radius (0.5), vision_opacity (0.3); arrow_length 0.25, arrow_width 0.03. |
| `CoordinateSystem(id, x=0, y=0, psi=0, **config)` | Small frame. Config: x_color, y_color, origin_color, length (0.25 m), width (0.02 m), opacity, label_color, label_px, layer (2). |
| `MapObjectGroup(id, name=None, visible=True, dim=False)` | Container for objects and sub-groups. |
| `Common map object config` | name (default the id), highlight (False), visible (True), dim (False), show_trail (False; trail tuning via frontend-only keys trail_min_dist, trail_min_dt, trail_half_life_ms, trail_max_len, trail_max_alpha, trail_size_scale), show_name (True), show_coordinates (False), tooltip (no effect found in the code). |

## Good to know

- Each MapWidget runs its own WebSocket server (from port 8700 upwards) that the browser must reach in addition to the GUI port.
- MapWidget.getConfiguration() returns an empty dict, so the common Widget options (border, tooltip, disabled, dim, ...) are not sent to the browser for this widget; they are also reported as undeclared MapConfig options.
- Map clicks are Events on widget.map.events (use .on(callback) or .wait()), not entries in widget.callbacks.

---
Source: `bilbolab_gui/lib/map/map.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
