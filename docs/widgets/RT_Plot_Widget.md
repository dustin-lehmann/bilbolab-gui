# RT_Plot_Widget

![RT_Plot_Widget](../images/widgets/RT_Plot_Widget.gif)

Scrolling real-time line chart (Chart.js streaming): Python samples the latest value of every time series at a fixed rate and pushes it over a dedicated WebSocket to the browser.

Category: [Plots](../Widget-Reference.md#plots)  
Import: `from bilbolab_gui.plots import RT_Plot_Widget`

## Example

```python
from bilbolab_gui.plots import RT_Plot_Widget

plot = RT_Plot_Widget(widget_id='motion', plot_config={'title': 'Motion', 'x_axis_config': {'window_time': 20}})
plot.plot.add_y_axis('speed', config={'label': 'Speed [m/s]', 'min': 0, 'max': 1.5})
speed = plot.plot.add_timeseries('speed', config={'y_axis': 'speed', 'name': 'speed', 'color': [0.3, 0.65, 0.95, 1]})
page.add(plot, row=1, column=1, width=24, height=10)
speed.set_value(robot.speed)          # in your loop
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id (str or None; None generates 'widget_<uuid>'). The backend plot is named '<widget_id>_plot'. |
| `plot_config` | Dict whose keys are unpacked as keyword arguments into RT_Plot_Backend: the backend arguments below (server_port, Ts, buffer_size, x_axis_config, plot_config) and any RT_PlotConfig key (title, show_legend, ...). Default None. |
| `**kwargs` | Passed both to the Widget base (common options) and to RT_Plot_Backend, so RT_PlotConfig keys can also be given directly; common Widget options given here are also reported as undeclared RT_PlotConfig options. |
| `plot_config.server_port` | Port of the plot's own WebSocket server. Default None: ports are handed out from 8800 upwards, one per plot (no check whether the port is free). |
| `plot_config.Ts` | Sampling period in seconds at which the current value of every time series is sent to the browser. Default 0.05. |
| `plot_config.buffer_size` | Number of recent samples kept in Python and sent to a browser that connects later, so the chart is not empty. 0 disables the history. Default 0. |
| `plot_config.x_axis_config` | Dict for the time axis with the keys x_axis_config.* below. Default {}. |
| `plot_config.x_axis_config.window_time` | Visible time window in seconds. Default 10. |
| `plot_config.x_axis_config.pre_delay` | Delay in seconds by which the chart trails real time (Chart.js streaming 'delay'). Default 0.1. |
| `plot_config.x_axis_config.display_format` | Time label format (Luxon/moment-style string) used for second, minute and hour ticks and the tooltip. Default 'HH:mm:ss'. |
| `plot_config.x_axis_config.step_display` | Tick step in seconds; when set the axis uses unit 'second' with this step, None lets Chart.js choose. Default None. |
| `plot_config.plot_config` | Nested dict of RT_PlotConfig keys, merged with (and overridden by) RT_PlotConfig keys given at the top level of plot_config. Default None. |
| `plot_config.title` | Chart title text. Default None, which becomes the backend id '<widget_id>_plot'. |
| `plot_config.show_title` | Show the title. Default True. |
| `plot_config.title_position` | Chart.js title position: 'top', 'bottom', 'left' or 'right'. Default 'top'. |
| `plot_config.title_font_size` | Title font size in px. Default 11. |
| `plot_config.title_color` | Title color, RGB(A) list 0..1. Default [0.8, 0.8, 0.8]. |
| `plot_config.background_color` | Canvas background color, RGBA 0..1. Default [1, 1, 1, 0] (transparent). |
| `plot_config.time_ticks_color` | Color of the time-axis tick labels and grid lines. Default [0.5, 0.5, 0.5]. |
| `plot_config.force_major_ticks` | Adds a plugin that forces major ticks on the time axis. Default False. |
| `plot_config.show_legend` | Show the legend (each entry shows the latest value). Default True. |
| `plot_config.legend_position` | Chart.js legend position: 'top', 'bottom', 'left', 'right'. Default 'bottom'. |
| `plot_config.legend_align` | Chart.js legend alignment: 'start', 'center', 'end'. Default 'start'. |
| `plot_config.legend_fullsize` | Chart.js legend fullSize flag. Default False. |
| `plot_config.legend_font_size` | Legend font size in px (monospace). Default 10. |
| `plot_config.legend_label_type` | 'point' draws point-style legend markers; any other value draws boxes. Default 'point'. |
| `plot_config.legend_label_size` | Width and height of the legend marker in px. Default 6. |
| `plot_config.use_queue` | If True, every received sample is queued and added on the next chart refresh instead of being pushed directly. Default False. |
| `plot_config.use_local_time` | If True the browser time-stamps samples on arrival; if False the timestamp sent by Python is used. Default True. |
| `plot_config.max_points_per_dataset` | Maximum points kept per series in the browser (at least 500 is always kept). Default 5000. |
| `plot_config.update_time` | Chart refresh period in seconds, read only by the frontend (default 0.1 there). Not declared in RT_PlotConfig, so passing it logs a warning but it is still forwarded. |
| `add_y_axis config: label` | Axis title text. Default '' (the axis id is shown). |
| `add_y_axis config: side` | 'left' or 'right'. Default 'left'. |
| `add_y_axis config: precision` | Decimals of the tick labels. Default 2. |
| `add_y_axis config: grid` | Draw horizontal grid lines for this axis. Default True. |
| `add_y_axis config: show_label` | Show the axis title. Default True. |
| `add_y_axis config: visible` | Show the axis (ticks, title, grid); hidden axes still scale their series. Default True. |
| `add_y_axis config: color` | Tick and label color, RGBA 0..1. Default [0.8, 0.8, 0.8, 1.0]. |
| `add_y_axis config: grid_color` | Grid line color, RGBA 0..1. Default [0.5, 0.5, 0.5, 0.4]. |
| `add_y_axis config: min` | Fixed lower bound; None autoscales. Default None. |
| `add_y_axis config: max` | Fixed upper bound; None autoscales. Default None. |
| `add_y_axis config: highlight_zero` | Draw the zero grid line thicker. Default True. |
| `add_y_axis config: font_size` | Tick font size in px. Default 10. |
| `add_timeseries config: y_axis` | Id of the y-axis the series is drawn on (required). If it does not exist in the browser it is created there with defaults. |
| `add_timeseries config: name` | Legend name. Default '' (the series id). |
| `add_timeseries config: unit` | Unit string stored with the dataset. Default None. |
| `add_timeseries config: color` | Line color, RGBA 0..1. Default [0.8, 0.8, 0.8, 1.0]. |
| `add_timeseries config: fill_color` | Area fill color, RGBA 0..1. Default [0.8, 0.8, 0.8, 0.15]. |
| `add_timeseries config: fill` | Fill the area under the line. Default False. |
| `add_timeseries config: tension` | Bezier smoothing, 0 = straight segments. Default 0.0. |
| `add_timeseries config: visible` | Show the series. Default True. |
| `add_timeseries config: precision` | Decimals of the value shown in the legend. Default 2. |
| `add_timeseries config: width` | Line width in px. Default 2. |
| `add_timeseries config: line_dash` | Dash pattern in px, e.g. [6, 4]; None draws a solid line. Default None. |
| `add_timeseries config: line_dash_offset` | Dash offset in px. Default 0.0. |
| `add_timeseries config: line_cap` | 'butt', 'round' or 'square'. Default 'butt'. |
| `add_timeseries config: line_join` | 'miter', 'bevel' or 'round'. Default 'miter'. |
| `add_timeseries config: stepped` | Step interpolation: False, True, 'before', 'after' or 'middle'. Default False. |
| `add_timeseries config: value` | Initial value of the series. Default 0.0. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | — | — |

## Methods and properties

| | |
|---|---|
| `plot.add_y_axis(y_axis: str \| Y_Axis, config: dict = None) -> Y_Axis` | Create a y-axis by id (or register a Y_Axis object) with the config keys above; raises ValueError if the id exists. |
| `plot.remove_y_axis(id)` | Remove a y-axis; raises ValueError if it does not exist. |
| `plot.add_timeseries(timeseries: str \| TimeSeries, config: dict = None) -> TimeSeries` | Create a time series by id with the config keys above (y_axis required); raises ValueError if the id exists. |
| `plot.remove_timeseries(timeseries: str \| TimeSeries)` | Remove a series; unknown ids are ignored. |
| `plot.remove_all_timeseries()` | Remove every series. |
| `plot.update_x_axis(config: dict = None, **kwargs)` | Change x-axis keys (window_time, pre_delay, display_format, step_display); unknown keys are ignored. |
| `plot.clear()` | Clear the plotted data in the browser. |
| `timeseries.set_value(value: float)` | Set the current value; it is sent with the next sample (every Ts seconds), so a value that is not set again is drawn as a flat line. |
| `timeseries.update(**patch)` | Change series config fields and push them to the browser. |
| `timeseries.show() / hide() / set_visibility(visible: bool)` | Show or hide the series. |
| `y_axis.update(**patch)` | Change axis config fields and push them to the browser. |
| `y_axis.show() / hide() / set_visibility(visible: bool)` | Show or hide the axis. |

## Good to know

- Every RT_Plot_Widget starts its own WebSocket server (ports from 8800 upward), and the browser must be able to reach it in addition to the main GUI port.
- A y-axis added with add_y_axis after a browser is connected is sent with the wrong key (the JS reads payload.id, Python sends 'name'), so add axes before the page connects; series whose axis is missing get a default axis in the browser, and a reconnect rebuilds everything from the full state.
- Do not give the same key both inside plot_config and as a keyword argument (and never server_host): both are unpacked into one call and Python raises TypeError for duplicate keywords.

---
Source: `bilbolab_gui/lib/plot/realtime/rt_plot.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
