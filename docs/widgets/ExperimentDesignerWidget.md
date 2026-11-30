# ExperimentDesignerWidget

A node editor for experiments: actions (flow, timing, events, variables, logging and the actions of your robot or setup) connected on a canvas, with an action catalog, an inspector for parameters, variables and events, templates, undo and tabs. Play sends the experiment as YAML to Python; during a run the nodes can show which action is active.

Category: [Experiments](../Widget-Reference.md#experiments)  
Import: `from bilbolab_gui.widgets import ExperimentDesignerWidget`

## Example

```python
from bilbolab_gui.widgets import ExperimentDesignerWidget

def on_play(yaml, file_path, **kwargs):
    print(yaml)                           # the experiment as YAML: hand it to your experiment runner

designer = ExperimentDesignerWidget('designer',
                                    actions='my_robot_actions.json',     # a JSON file, a dict, or a list of them
                                    templates='experiment_templates',    # <folder>/<category>/<name>.yaml
                                    on_play=on_play)
page.add(designer, row=1, column=1, width=50, height=18)
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Id of the widget. |
| `on_play` | Registered on callbacks.play: called with widget=, yaml=, file_path= when Play is pressed. |
| `on_stop` | Registered on callbacks.stop: called with widget= when Stop is pressed. |
| `actions` | Action library of the robot or setup: path of a JSON file, a dict, or a list of these. Each library has 'id' (default: file name), 'label', 'categories', 'actions', 'requirements', 'guards' (see the notes). With several, a selector in the toolbar switches between them. The built-in actions are always there. |
| `templates` | Folder of the program's templates, <folder>/<category>/<name>.yaml. Shown in the Templates menu next to the built-in ones, with their YAML sent through the GUI connection. Save Template, rename and delete work on this folder (created on the first save); without it, templates cannot be saved. |
| `templates_label` | Name of the program's templates in the menu; default the label of the first action library, else 'Templates'. |
| `**kwargs` | Options of ExperimentDesignerWidgetConfig and the common options. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `action_library` | — | Id of the action library selected when the page opens; default the last one selected in this browser, else the first. An enum member is accepted (its value is used). |
| `dark_mode` | `True` | Dark colors (default True); False uses the light theme. |
| `read_only` | `False` | Only show the experiment: no editing, no Play/Stop bar. Default False. |
| `show_experiment_tabs` | `False` | Show the tab bar for several open experiments. Default False. |
| `show_toolbar` | `True` | Show the toolbar (library selector, New/Open/Templates/Save/Import, undo, layout). Default True. |
| `show_yaml_preview` | `False` | Show a panel with the YAML of the experiment. Default False. |
| `transparent` | `False` | Transparent background, so the widget blends into the page. Default False. |

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `first_built` | Once, when a browser shows the widget for the first time (it is built while visible). | No arguments. |
| `play` | Play is pressed (in the widget or its pop-out window). | widget=, yaml= (the experiment as YAML text), file_path= (path of the open file, or None) |
| `stop` | Stop is pressed. | widget= |

## Methods and properties

| | |
|---|---|
| `set_actions(actions, select=None)` | Replace the action libraries (same forms as the argument) in all open pages; select picks one by id. |
| `set_templates(folder, label=None)` | Use another templates folder (None: none). |
| `reload_templates()` | Read the templates folder again and send it to the open pages, e.g. after files changed on disk. |
| `load_experiment(yaml)` | Show an experiment given as YAML text. |
| `set_mode('edit' \| 'playback')` | Playback shows the run state of the actions and blocks editing. |
| `set_action_state(action_id, state) / set_action_states({id: state}) / clear_action_states()` | Color nodes by state: 'normal', 'active', 'highlighted', 'dimmed', 'completed', 'error'. |
| `run(runner) / connect_runner(runner) / disconnect_runner()` | Follow a running experiment: playback mode, actions dimmed, active and completed ones colored from the runner's events. The runner is duck-typed (BilboLab's ExperimentRunner fits). |
| `add_node(node_type, x, y, node_id=None, parent_id=None, **params) / remove_node / update_node_params / add_edge / remove_edge / set_variable / set_meta` | Edit the graph from Python; every open page follows. |
| `graph / get_graph_state()` | The graph as Python keeps it (nodes, edges, meta), updated by every edit in a browser. |
| `current_file_path` | Path of the experiment file last opened or saved through the Open/Save buttons (native file dialogs on the computer running Python). |
| `action_libraries / templates_dir` | The libraries and the templates folder in use. |

## Good to know

- Action library format: {"id": "my_robot", "label": "My Robot", "categories": {"drive": {"label": "Drive", "color": "#fd9644", "icon": "▶"}}, "actions": {"drive": {"category": "drive", "description": "...", "transitionPorts": ["done"], "params": {"speed": {"type": "float", "default": 0.2, "required": true, "description": "m/s", "options": [...]}}, "dataDefs": {"distance": {"type": "float"}}}}, "requirements": {...}, "guards": {...}}. Parameter types: str, int, float, bool, list, dict; 'error' is an implicit port. Requirements and guards have params only; a requirement can map to a flat YAML key with "yamlMapping": {"type": "param", "key": "mode", "param": "mode"}.
- Everything reaches the browser through the GUI connection (configuration and function calls), so the widget works with the built front end and with the Vite dev server alike; the built-in actions and templates (lib/experiment/templates/builtin) are bundled into the front end.
- The pop-out button opens the designer in its own window (experiment-designer-popup.html) with the same libraries and templates; edits and Play go through the widget. Opened on its own, that page has the built-in actions and templates only.
- The options are read when the page is built; updateConfig() does not change an open designer.
- Open, Save and Save As show native file dialogs on the computer that runs Python (macOS, Windows, Linux with zenity or kdialog).

---
Source: `bilbolab_gui/lib/objects/python/experiment_designer.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
