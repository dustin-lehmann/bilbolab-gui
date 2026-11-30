# StateMachineWidget

![StateMachineWidget](../images/widgets/StateMachineWidget.gif)

Shows the states of any state machine as a row or column of colored circles with labels, highlights the current state and reports clicks on states reachable from it. It is BilboModeWidget with a general constructor (states/transitions/current).

Category: [Feedback](../Widget-Reference.md#feedback)  
Import: `from bilbolab_gui.widgets import StateMachineWidget`

## Example

```python
from bilbolab_gui.widgets import StateMachineWidget

machine = StateMachineWidget('machine', states={'idle': 'Idle', 'armed': 'Armed', 'running': 'Running'},
                             transitions=[('idle', 'armed'), ('armed', 'running'), ('running', 'idle')])
page.add(machine, row=1, column=1, width=18, height=5)

def on_click(widget, mode_id, *args, **kwargs):
    if machine.can_go_to(mode_id):
        machine.set_state(mode_id)

machine.callbacks.mode_clicked.register(on_click)
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Id of the widget; auto-generated when None. |
| `states` | {id: name}, {id: (name, color)} or a list of dicts {'id', 'name', 'color'}. Default color [0.36, 0.61, 0.86]. |
| `transitions` | Pairs (from, to); both ends must be known states or ValueError is raised. Determines which states can be clicked. |
| `current` | Id of the initial state; default the first state. Unknown ids raise ValueError. |
| `**kwargs` | Styling options of BilboModeWidgetConfig. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `available_modes` | `[]` (browser) | List of state ids reachable from the current one. Computed and sent by Python; not meant to be set by the user. Other states are drawn dimmed and dotted and cannot be clicked. |
| `background_color` | `[0.15, 0.15, 0.18, 0.2]` | Background of the widget. Python default [0.15, 0.15, 0.18, 0.2], JS default [0.15, 0.15, 0.18, 1]. |
| `circle_active_border_color` | `[1, 1, 1, 0.8]` | Border color of the current circle and of available circles on hover. Default [1, 1, 1, 0.8]. |
| `circle_border_color` | `[1, 1, 1, 0.3]` | Border color of available state circles. Default [1, 1, 1, 0.3]. |
| `circle_border_width` | `2` | Border width of the circles in px. Default 2. |
| `circle_hover_scale` | `1.08` | Meant as the hover zoom factor (CSS .bmw-mode:hover scale), but the widget's injected style sets transform: none !important on .bmw-mode, so no visible effect was found. |
| `current_mode` | `'OFF'` | Id of the current state; set internally from current. Drawn at full brightness with an inset ring blended from white and the state color. |
| `edges` | `[["OFF", "BALANCING"], ["BALANCING", …` | List of [from, to] transitions; set internally from transitions. Only used to decide which states are available (clickable) from the current one. |
| `label_color` | `[1, 1, 1, 0.9]` | Color of the state labels. Default [1, 1, 1, 0.9]. |
| `line_color` | `[1, 1, 1, 0.2]` | Color of the connecting lines. Default [1, 1, 1, 0.2]. |
| `line_width` | `2` | Width of the connecting lines in px. Default 2. |
| `modes` | `[{"id": "OFF", "name": "Off", "color"…` | List of state dicts {'id', 'name', 'color'}; set internally from states. Each becomes a circle in list order filled with its color. |
| `orientation` | `'horizontal'` | 'horizontal' (states in a row, default) or 'vertical' (states in a column, labels to the right). |
| `padding` | `16` | Maximum inner padding in px; it is scaled down for small widgets (at most 8% of the smaller side, at least 4 px). Default 16. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | Inherited from Widget. | As defined by the base Widget. |
| `mode_changed` | The current state changed via set_state()/setMode()/current_mode (not on a click by itself). | Keyword arguments widget=<the widget>, old_mode=<previous id>, new_mode=<new id>. |
| `mode_clicked` | The user clicked the current state or a state reachable from it. | Keyword arguments widget=<the widget>, mode_id=<clicked state id>, sender=<client>. |

## Methods and properties

| | |
|---|---|
| `state (property) -> str` | Id of the current state. |
| `set_state(state_id)` | Make a state current (raises ValueError if unknown). Does not check the transitions. |
| `can_go_to(state_id) -> bool` | True if there is a transition from the current state to this one. |
| `setModes(modes) / setEdges(edges)` | Replace the states or transitions (inherited from BilboModeWidget); also via the modes/edges properties. |
| `setOrientation(orientation)` | Switch between 'horizontal' and 'vertical'. |
| `getAvailableModes() -> list[str] / isModeAvailable(mode_id) -> bool` | States reachable from the current one. |
| `getModeById(mode_id) -> dict \| None` | Look up a state dict. |

## Good to know

- Clicking a state does not change it; register mode_clicked and call set_state() yourself.
- Lines follow the transitions: neighbouring states get a straight line, others an arc above the row; one-way transitions have an arrow head. Without transitions the states are connected in order.
- Transitions are directed: add both (a, b) and (b, a) for a two-way transition.

---
Source: `bilbolab_gui/lib/objects/python/state_machine.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
