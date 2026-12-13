# Widget reference

Every widget with its options and defaults, callbacks and events, methods, an example and an animation. The pages are generated from the code, so they list every option a widget really has; options that are accepted but do nothing are listed separately on each page.

Options all widgets share: [Common options](widgets/Common-Options.md).

## Buttons

| | Widget | |
|---|---|---|
| <img src="images/widgets/Button.gif" width="220"> | [Button](widgets/Button.md) | A clickable tile with a text label, optional icons and an optional background image. |
| <img src="images/widgets/MultiStateButton.gif" width="220"> | [MultiStateButton](widgets/MultiStateButton.md) | A button that shows one of a fixed list of named states, with a row of indicator dots (one per state). |
| <img src="images/widgets/ConfirmButton.gif" width="220"> | [ConfirmButton](widgets/ConfirmButton.md) | A Button for actions that should not happen by accident. |

## Inputs

| | Widget | |
|---|---|---|
| <img src="images/widgets/SliderWidget.gif" width="220"> | [SliderWidget](widgets/SliderWidget.md) | A flat fill-bar slider: the whole tile is the track and the fill shows the value. |
| <img src="images/widgets/ClassicSliderWidget.gif" width="220"> | [ClassicSliderWidget](widgets/ClassicSliderWidget.md) | A conventional slider with a stem, a fill and a draggable handle, plus a title and a value label. |
| <img src="images/widgets/RotaryDialWidget.gif" width="220"> | [RotaryDialWidget](widgets/RotaryDialWidget.md) | A round dial drawn on a canvas, with an arc that fills with the value and the number in the middle. |
| <img src="images/widgets/MultiSelectWidget.gif" width="220"> | [MultiSelectWidget](widgets/MultiSelectWidget.md) | A drop-down selector that shows the label of the selected option in a tile and opens the browser's native option list when clicked. |
| <img src="images/widgets/CheckboxWidget.gif" width="220"> | [CheckboxWidget](widgets/CheckboxWidget.md) | A labelled checkbox that sends its checked state to Python when toggled. |
| <img src="images/widgets/InputWidget.gif" width="220"> | [InputWidget](widgets/InputWidget.md) | A single-line text field with a title that commits its text to Python on Enter. |
| <img src="images/widgets/JoystickWidget.gif" width="220"> | [JoystickWidget](widgets/JoystickWidget.md) | An on-screen joystick: a round base with a draggable knob that reports an (x, y) position in -1..1 (up is +y) to Python. |
|  | [ColorPickerWidget](widgets/ColorPickerWidget.md) | A colour picker with three switchable modes (hue/saturation wheel with a brightness slider, saturation/value box with a hue slider, RGB and HSV sliders with number fields), a hex field, a preview and optional preset swatches. |

## Displays

| | Widget | |
|---|---|---|
| <img src="images/widgets/DigitalNumberWidget.gif" width="220"> | [DigitalNumberWidget](widgets/DigitalNumberWidget.md) | A numeric readout with fixed-width digits, optional unit, title and value-dependent coloring. |
| <img src="images/widgets/SparklineNumber.gif" width="220"> | [SparklineNumber](widgets/SparklineNumber.md) | A DigitalNumberWidget with a small trace of its recent values drawn behind the number, for showing a trend without a full plot. |
| <img src="images/widgets/DigitalClockWidget.gif" width="220"> | [DigitalClockWidget](widgets/DigitalClockWidget.md) | A stopwatch-style time display that counts up in discrete steps, rendered in the browser from a start time. |
| <img src="images/widgets/TextWidget.gif" width="220"> | [TextWidget](widgets/TextWidget.md) | Displays a block of text, optionally with a title line above it. |
| <img src="images/widgets/StatusWidget.gif" width="220"> | [StatusWidget](widgets/StatusWidget.md) | A list of status rows, each with a colored dot, a label and a status text. |
| <img src="images/widgets/LineScrollWidget.gif" width="220"> | [LineScrollWidget](widgets/LineScrollWidget.md) | A scrolling log/terminal view that appends text lines, optionally with a time stamp. |
| <img src="images/widgets/ImageWidget.gif" width="220"> | [ImageWidget](widgets/ImageWidget.md) | Shows a static image from a file path, URL or data URI. |
| <img src="images/widgets/UpdatableImageWidget.gif" width="220"> | [UpdatableImageWidget](widgets/UpdatableImageWidget.md) | An image display whose content is replaced at runtime, e.g. |

## Indicators

| | Widget | |
|---|---|---|
| <img src="images/widgets/CircleIndicator.gif" width="220"> | [CircleIndicator](widgets/CircleIndicator.md) | A colored circle used as a status lamp, which can blink continuously or flash once. |
| <img src="images/widgets/LoadingIndicator.gif" width="220"> | [LoadingIndicator](widgets/LoadingIndicator.md) | A spinning ring that shows that something is in progress. |
| <img src="images/widgets/ProgressIndicator.gif" width="220"> | [ProgressIndicator](widgets/ProgressIndicator.md) | A horizontal progress bar with an optional title and label text, showing a fraction between 0 and 1. |
| <img src="images/widgets/BatteryIndicatorWidget.gif" width="220"> | [BatteryIndicatorWidget](widgets/BatteryIndicatorWidget.md) | A battery icon whose fill width and color show a charge level, with a percentage or voltage label. |
| <img src="images/widgets/ConnectionIndicator.gif" width="220"> | [ConnectionIndicator](widgets/ConnectionIndicator.md) | Three signal bars that show a connection quality of low, medium or high. |
| <img src="images/widgets/InternetIndicator.gif" width="220"> | [InternetIndicator](widgets/InternetIndicator.md) | A globe icon that shows whether an internet connection is available; crossed out when not. |
| <img src="images/widgets/NetworkIndicator.gif" width="220"> | [NetworkIndicator](widgets/NetworkIndicator.md) | A Wi-Fi/network icon that shows whether a network is available; crossed out when not. |
| <img src="images/widgets/JoystickIndicator.gif" width="220"> | [JoystickIndicator](widgets/JoystickIndicator.md) | A gamepad icon that shows whether a joystick is connected; crossed out when not. |

## Tables

| | Widget | |
|---|---|---|
| <img src="images/widgets/Table.gif" width="220"> | [Table](widgets/Table.md) | A data table with typed columns (text, text input, number, slider, checkbox, indicator, select, multi-select, button), rows and optional collapsible row groups. |
| <img src="images/widgets/ParameterTable.gif" width="220"> | [ParameterTable](widgets/ParameterTable.md) | An editor for a set of parameters built from a dataclass, any object or a dict: one row per field with a number/text input, checkbox or select, plus a footer with status text, Revert and Apply. |

## Feedback

| | Widget | |
|---|---|---|
| <img src="images/widgets/LogViewer.gif" width="220"> | [LogViewer](widgets/LogViewer.md) | A scrolling list of log entries with time, level and source, with level filter buttons, a text search, an entry count and a Clear button. |
| <img src="images/widgets/Timeline.gif" width="220"> | [Timeline](widgets/Timeline.md) | A horizontal time strip that scrolls with time and shows single events as markers and phases as bars, with 'now' at the right edge. |
| <img src="images/widgets/StateMachineWidget.gif" width="220"> | [StateMachineWidget](widgets/StateMachineWidget.md) | Shows the states of any state machine as a row or column of colored circles with labels, highlights the current state and reports clicks on states reachable from it. |

## Experiments

| | Widget | |
|---|---|---|
|  | [ExperimentDesignerWidget](widgets/ExperimentDesignerWidget.md) | A node editor for experiments: actions (flow, timing, events, variables, logging and the actions of your robot or setup) connected on a canvas, with an action catalog, an inspector for parameters, variables and events, templates, undo and tabs. |
|  | [ExperimentViewerWidget](widgets/ExperimentViewerWidget.md) | Shows the result of an experiment run: overview (id, status, duration, robot), action timeline and table, log, config/meta, and a sample plotter with plot presets. |

## Plots

| | Widget | |
|---|---|---|
| <img src="images/widgets/RT_Plot_Widget.gif" width="220"> | [RT_Plot_Widget](widgets/RT_Plot_Widget.md) | Scrolling real-time line chart (Chart.js streaming): Python samples the latest value of every time series at a fixed rate and pushes it over a dedicated WebSocket to the browser. |
| <img src="images/widgets/LinePlotWidget.gif" width="220"> | [LinePlotWidget](widgets/LinePlotWidget.md) | Static x/y line chart (Chart.js) built from Python: y-axes, series of (x, y) points and straight line segments, sent through the main GUI connection. |

## Map and 3D

| | Widget | |
|---|---|---|
| <img src="images/widgets/MapWidget.gif" width="220"> | [MapWidget](widgets/MapWidget.md) | 2D canvas map in world coordinates (metres) with tiles, grid, zoom and pan, on which Python places and moves map objects; it runs its own WebSocket server. |
| <img src="images/widgets/BabylonWidget.gif" width="220"> | [BabylonWidget](widgets/BabylonWidget.md) | Widget that embeds a BabylonJS 3D scene; the scene itself is a separate BabylonVisualization object with its own WebSocket server, attached with set_babylon(). |

## Layout

| | Widget | |
|---|---|---|
| <img src="images/widgets/Grid.gif" width="220"> | [Grid](widgets/Grid.md) | The layout-node name for Widget_Group: a grid of cells that holds widgets or other layout nodes, placed like on a page. |
| <img src="images/widgets/Stack.gif" width="220"> | [Stack](widgets/Stack.md) | A layout node that lines its children up in a column or a row, each with a fixed size in px or a share of the remaining space. |
| <img src="images/widgets/Tabs.gif" width="220"> | [Tabs](widgets/Tabs.md) | A layout node that shows one child at a time, chosen with a tab bar. |
| <img src="images/widgets/Collapsible.gif" width="220"> | [Collapsible](widgets/Collapsible.md) | A layout node with a header bar that folds its single child away or shows it again. |

## Groups

| | Widget | |
|---|---|---|
| <img src="images/widgets/Widget_Group.gif" width="220"> | [Widget_Group](widgets/Widget_Group.md) | A grid container that places child widgets in cells addressed by row/column with a width/height span, like a page. |
| <img src="images/widgets/GroupPageWidget.gif" width="220"> | [GroupPageWidget](widgets/GroupPageWidget.md) | A container that holds several PagedWidgetGroup grids and shows one at a time, switched with a bar of buttons or icons. |

---
Generated by `tools/widget_docs.py`.
