# LinePlotWidget

![LinePlotWidget](../images/widgets/LinePlotWidget.gif)

Static x/y line chart (Chart.js) built from Python: y-axes, series of (x, y) points and straight line segments, sent through the main GUI connection.

Category: [Plots](../Widget-Reference.md#plots)  
Import: `from bilbolab_gui.plots import LinePlotWidget`

## Example

```python
from bilbolab_gui.plots import LinePlotWidget

curve = LinePlotWidget(widget_id='curve', title='Step response')
curve.plot.add_y_axis('y', label='Amplitude', min=-1.2, max=1.2)
curve.plot.x_axis.set(min=0, max=10, label='Time [s]')
series = curve.plot.add_series('response', y_axis='y', width=2, color=[0.3, 0.8, 0.6])
page.add(curve, row=1, column=1, width=20, height=10)
series.set([(0, 0), (1, 0.6), (2, 0.9), (3, 1.0)])
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id (required). The plot is named '<widget_id>_plot'. |
| `plot_config` | Dict for the plot. Only the key 'title' is read; all other keys are dropped (update_dict with allow_add=False). Default None. |
| `plot_config.title` | Chart title text. Default ''. |
| `**kwargs` | Common Widget options; a 'title' keyword also sets the chart title (it overrides plot_config['title']). |
| `set_theme.background_color` | Canvas background, RGBA 0..1. Python default (0, 0, 0, 0). |
| `set_theme.plot_background_color` | Fill color of the plotting area. Default (0.2, 0.2, 0.2, 0.5). |
| `set_theme.show_grid` | Show grid lines. Default True. |
| `set_theme.grid_color` | Grid line color. Default (0.5, 0.5, 0.5, 1). |
| `set_theme.grid_width` | Grid line width in px. Default 1. |
| `set_theme.grid_line_style` | 'solid', 'dashed' or 'dotted'. The widget sets 'dotted' after construction. |
| `set_theme.show_legend` | Show the legend. Default True. |
| `set_theme.legend_position` | 'top', 'bottom', 'left' or 'right'. The widget sets 'bottom'. |
| `set_theme.legend_font_size` | Legend font size in px. Default 12. |
| `set_theme.legend_font_family` | Legend CSS font family. Default 'Roboto, sans-serif'. |
| `set_theme.legend_font_color` | Legend text color. Default (0.8, 0.8, 0.8, 1). |
| `set_theme.show_title` | Show the title. Default True. |
| `set_theme.title_font_size` | Title font size in px. Default 12. |
| `set_theme.title_font_family` | Title CSS font family. Default 'Roboto, sans-serif'. |
| `set_theme.title_font_color` | Title color. Default [0.8, 0.8, 0.8, 1]. |
| `set_theme.border_color` | Color of the border drawn around the plot container. The widget sets (0.4, 0.4, 0.4, 1). |
| `set_theme.border_width` | Width of that border in px. The widget sets 1. |
| `x_axis.set keys: type` | Chart.js scale type: 'linear', 'time', 'log', 'category'. Default 'linear'. |
| `x_axis.set keys: min / max` | Axis bounds as numbers, or 'auto' to fit the data. Default 'auto'. |
| `x_axis.set keys: step_size` | Tick step. Default 1. |
| `x_axis.set keys: color` | Axis line and tick color. Default (0.7, 0.7, 0.7, 1). |
| `x_axis.set keys: label` | Axis title; empty hides it. Default 'Time [s]'. |
| `x_axis.set keys: label_font_size / label_font_family / label_font_color` | Axis title font size (12), family ('Roboto, sans-serif') and color (None = theme default). |
| `x_axis.set keys: auto_skip` | Hide overlapping tick labels (ignored in 'custom' mode). Default True. |
| `x_axis.set keys: ticks_mode` | 'auto' or 'custom'; 'custom' shows only the values in ticks. Default 'auto'. |
| `x_axis.set keys: ticks` | Explicit tick values used in 'custom' mode. Default []. |
| `x_axis.set keys: major_ticks` | Tick positions drawn emphasized. Default []. |
| `x_axis.set keys: major_ticks_width` | Grid line width at major ticks. Default 1. |
| `x_axis.set keys: major_ticks_color` | Color at major ticks; 'grid' uses the grid color. Default 'grid'. |
| `x_axis.set keys: major_ticks_force_label` | Always label major ticks. Default True. |
| `x_axis.set keys: unit / id` | unit: no effect found in the code; id is fixed to 'x'. |
| `add_y_axis keys` | Same keys as the x axis (type 'linear' \| 'log', min, max, step_size default 0, color, label default '', label_font_*, auto_skip, ticks_mode, ticks, major_ticks, major_ticks_width default 2, major_ticks_color, major_ticks_force_label) plus position: 'left' or 'right' (default 'left'). unit: no effect found in the code. |
| `add_series keys: y_axis` | Id of the y-axis the series uses. Default 'y'. |
| `add_series keys: color` | Line color, RGBA 0..1. Default (0, 0, 1, 1). |
| `add_series keys: width` | Line width in px. Default 1. |
| `add_series keys: tension` | Curve smoothing 0..1. Default 0. |
| `add_series keys: line_style` | 'solid', 'dashed' ([5,5]) or 'dotted' ([2,2]). Default 'solid'. |
| `add_series keys: marker` | 'none', 'circle' or 'square' (other values draw no marker). Default 'none'. |
| `add_series keys: marker_fill` | Fill the markers with the line color. Default True. |
| `add_series keys: marker_size` | Marker radius in px. Default 5. |
| `add_series keys: fill` | Fill the area under the line. Default False. |
| `add_series keys: fill_color` | Fill color. Default (0, 0, 1, 0.2). |
| `add_series keys: visible` | Show the series. Default True. |
| `add_series keys: show_in_legend` | List the series in the legend. Default True. |
| `add_series keys: unit` | Stored on the dataset; no effect found in the code. |
| `add_line keyword arguments` | color (default (0, 0, 0, 1)), width (1), line_style ('solid' \| 'dashed' \| 'dotted'), label (''; a non-empty label also shows the line in the legend), y_axis (None), line_id (None). |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `title` | `'Curve'` | Chart title text, given as a keyword argument or in plot_config. Default ''. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | — | — |

## Methods and properties

| | |
|---|---|
| `plot.set_title(title: str)` | Set the title in the Python config; it is only sent with the next full payload (page load), not live. |
| `plot.set_theme(**kwargs)` | Merge LinePlotConfig keys into the plot config; like set_title it is not pushed live. |
| `plot.add_y_axis(axis_id: str, **kwargs) -> YAxis` | Add a y-axis with the keys above and send it to the browser. |
| `plot.remove_y_axis(axis_id: str)` | Remove a y-axis. |
| `plot.get_y_axis(axis_id) -> YAxis \| None` | Look up a y-axis. |
| `y_axis.set(**kwargs)` | Change y-axis keys in Python only; not pushed live. |
| `plot.x_axis.set(**kwargs)` | Change x-axis keys and push them to the browser. |
| `plot.x_axis.add_tick(v) / remove_tick(v)` | Add a custom tick (switches ticks_mode to 'custom') or remove one. |
| `plot.add_series(series_id: str, points=None, **series_config) -> Series` | Add a series with optional initial [(x, y), ...] points. |
| `plot.get_series(series_id) / remove_series(series_id)` | Look up or remove a series. |
| `series.add(x, y)` | Append one point. |
| `series.set(points)` | Replace all points of the series. |
| `series.extend(points)` | Append points in Python; in the browser the series is replaced by just these points (it reuses setValues). |
| `series.remove_at_x(x)` | Remove points with exactly this x. |
| `plot.add_line(x1, y1, x2, y2, *, color, width, line_style, label, y_axis, line_id) -> LineSegment` | Draw a straight segment. |
| `plot.remove_line(line_id) / clear_lines()` | Remove one segment by id, or all segments. |
| `plot.clear()` | Remove all series, lines and y-axes. |

## Good to know

- Only 'title' is taken from plot_config; other plot options must be set with plot.set_theme(...) before the page is loaded, because set_theme, set_title and y_axis.set are not sent live.
- The constructor always applies legend_position='bottom', grid_line_style='dotted', border_color=(0.4, 0.4, 0.4, 1) and border_width=1 after the title, overriding the LinePlotConfig defaults.
- series.extend() replaces the browser's points with the new batch instead of appending; use series.set() with all points to stay consistent.

---
Source: `bilbolab_gui/lib/plot/lineplot/lineplot_widget.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
