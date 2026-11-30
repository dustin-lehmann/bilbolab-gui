"""
ExperimentDesignerWidget: a node editor for experiments (sequences of actions with flow, timing, events,
variables), saved and played as YAML. The widget is general: the built-in actions and templates ship with the
package (lib/experiment), the actions and templates of a robot or setup are given by the program:

    designer = ExperimentDesignerWidget('designer',
                                        actions='my_robot_actions.json',     # or a dict, or a list of them
                                        templates='experiment_templates/',   # <folder>/<category>/<name>.yaml
                                        on_play=lambda yaml, file_path, **_: run(yaml))

Everything reaches the browser through the GUI connection (widget configuration, updates, function calls), so
it works with the built front end and with the Vite dev server alike. Saving a template writes into the
program's templates folder.

Action library (JSON file or dict):

    {
      "id": "my_robot",                    # optional, default: the file name (or 'actions')
      "label": "My Robot",                 # optional, shown in the library selector and the catalog
      "categories": {"drive": {"label": "Drive", "color": "#fd9644", "icon": "▶"}},
      "actions": {
        "drive": {
          "category": "drive",
          "description": "Drive with a velocity for a time",
          "transitionPorts": ["done"],     # outgoing ports, 'error' is implicit
          "params": {"speed": {"type": "float", "default": 0.2, "required": true, "description": "m/s",
                               "options": null}},
          "dataDefs": {"distance": {"type": "float", "description": "driven distance"}}
        }
      },
      "requirements": {...},               # same structure as actions, no ports
      "guards": {...}                      # same structure as actions, no ports
    }
"""
from __future__ import annotations

import dataclasses
import enum
import json
import os
import re
import shutil
import threading
import time as _time
from typing import Any

from bilbolab_gui.utils.callbacks import callback_definition, CallbackContainer
from bilbolab_gui.utils.filepicker import pick_file, save_file
from bilbolab_gui.utils.logging_utils import Logger
from bilbolab_gui.lib.objects.objects import Widget, Widget_Callbacks
from bilbolab_gui.lib.objects.config import WidgetConfig
from bilbolab_gui.lib.objects.python.experiment_graph import ExperimentGraph

_logger = Logger('ExperimentDesigner')

_ITER_RE = re.compile(r'^(.+?)_iter(\d+)$')
_NAME_RE = re.compile(r'^[A-Za-z0-9_\-]+$')  # template and folder names (no paths)
_TEMPLATES_LIBRARY_ID = 'program'


def _status_name(status) -> str:
    """'RUNNING' for ActionStatus.RUNNING (any enum) or for the string 'running'."""
    if isinstance(status, enum.Enum):
        return status.name.upper()
    return str(status).upper()


def _title(name: str) -> str:
    return name.replace('_', ' ').title()


def _yaml_field(text: str, key: str) -> str:
    match = re.search(rf'^{key}:\s*(.*)$', text, re.MULTILINE)
    return match.group(1).strip().strip('"').strip("'") if match else ''


# === ACTION LIBRARIES =================================================================================================
def load_action_libraries(actions) -> list[dict]:
    """
    Normalise the `actions` argument of the widget into a list of library dicts with 'id' and 'label'.

    :param actions: path of a JSON file, a dict, or a list of these (None: no libraries)
    """
    if actions is None:
        return []
    if not isinstance(actions, (list, tuple)):
        actions = [actions]
    libraries = []
    for entry in actions:
        if isinstance(entry, (str, os.PathLike)):
            path = os.fspath(entry)
            with open(path, 'r', encoding='utf-8') as f:
                library = json.load(f)
            default_id = os.path.splitext(os.path.basename(path))[0]
        elif isinstance(entry, dict):
            library = dict(entry)
            default_id = 'actions'
        else:
            raise TypeError(f"Action library must be a path or a dict, not {type(entry).__name__}")
        if 'actions' not in library and not library.get('requirements') and not library.get('guards'):
            raise ValueError(f"Action library '{library.get('id', default_id)}' has no 'actions'")
        library_id = str(library.get('id') or library.get('robot') or default_id)
        library['id'] = library_id
        library.setdefault('label', library_id.upper() if len(library_id) <= 6 else _title(library_id))
        library.setdefault('categories', {})
        library.setdefault('actions', {})
        library.setdefault('requirements', {})
        library.setdefault('guards', {})
        libraries.append(library)
    ids = [lib['id'] for lib in libraries]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Action libraries need different ids, got {ids}")
    return libraries


# === TEMPLATES ========================================================================================================
def build_template_manifest(folder: str | None, library_id: str = _TEMPLATES_LIBRARY_ID,
                            label: str = 'Templates') -> dict:
    """
    Scan a templates folder (<folder>/<category>/<name>.yaml) into the manifest the designer shows, with the YAML
    of every template included. Returns {} without a folder.
    """
    if not folder:
        return {}
    folders = {}
    if os.path.isdir(folder):
        for folder_name in sorted(os.listdir(folder)):
            folder_path = os.path.join(folder, folder_name)
            if not os.path.isdir(folder_path) or folder_name.startswith('.'):
                continue
            templates = []
            for fname in sorted(os.listdir(folder_path)):
                if not fname.endswith(('.yaml', '.yml')):
                    continue
                try:
                    with open(os.path.join(folder_path, fname), 'r', encoding='utf-8') as f:
                        text = f.read()
                except OSError as e:
                    _logger.warning(f"Cannot read template {fname}: {e}")
                    continue
                template_id = fname.rsplit('.', 1)[0]
                templates.append({
                    'id': template_id,
                    'label': _title(_yaml_field(text, 'id') or template_id),
                    'file': f'{library_id}/{folder_name}/{fname}',
                    'description': _yaml_field(text, 'description'),
                    'yaml': text,
                })
            folders[folder_name] = {'label': _title(folder_name), 'templates': templates}
    return {library_id: {'label': label, 'folders': folders}}


@callback_definition
class ExperimentDesignerCallbacks(Widget_Callbacks):
    play: CallbackContainer
    stop: CallbackContainer


@dataclasses.dataclass
class ExperimentDesignerWidgetConfig(WidgetConfig):
    dark_mode: bool = True
    show_toolbar: bool = True
    show_yaml_preview: bool = False
    show_experiment_tabs: bool = False
    read_only: bool = False
    action_library: Any = None  # id of the action library selected at the start (default: the first)
    transparent: bool = False


class ExperimentDesignerWidget(Widget):
    """
        designer = ExperimentDesignerWidget('designer', actions='robot_actions.json', templates='templates/',
                                            on_play=lambda yaml, file_path, **_: print(yaml))

    :param actions: action library of the robot or setup: path of a JSON file, a dict, or a list of these (several
                    libraries can be switched in the toolbar). The built-in actions are always there.
    :param templates: folder with the program's templates, <folder>/<category>/<name>.yaml. Shown next to the
                      built-in templates; "Save Template" writes into it (created if missing).
    :param templates_label: name of the templates library in the menu (default: label of the first action library)
    :param on_play: called with (widget=, yaml=, file_path=) when Play is pressed
    :param on_stop: called with (widget=) when Stop is pressed
    """
    type = 'experiment_designer'

    callbacks: ExperimentDesignerCallbacks

    # === INIT =========================================================================================================
    def __init__(self, widget_id: str, on_play=None, on_stop=None, actions=None, templates: str | None = None,
                 templates_label: str | None = None, **kwargs):
        super().__init__(widget_id, **kwargs)

        self.config = ExperimentDesignerWidgetConfig.from_kwargs(kwargs, owner=self)
        if isinstance(self.config.action_library, enum.Enum):
            self.config.action_library = self.config.action_library.value
        self.callbacks = ExperimentDesignerCallbacks()

        self._action_libraries = load_action_libraries(actions)
        self._templates_dir = os.path.abspath(os.fspath(templates)) if templates else None
        self._templates_label = templates_label

        # Canonical graph model (source of truth)
        self._graph = ExperimentGraph()

        # File tracking for delegated file operations
        self._current_file_path = None

        # Runner connection state
        self._runner = None
        self._runner_action_ids = set()

        if on_play is not None:
            self.callbacks.play.register(on_play)
        if on_stop is not None:
            self.callbacks.stop.register(on_stop)

    # === GRAPH ACCESS =================================================================================================
    @property
    def graph(self) -> ExperimentGraph:
        return self._graph

    # === ACTIONS AND TEMPLATES ========================================================================================
    @property
    def action_libraries(self) -> list[dict]:
        return self._action_libraries

    @property
    def templates_dir(self) -> str | None:
        return self._templates_dir

    def set_actions(self, actions, select: str | None = None):
        """Replace the action libraries (same forms as the `actions` argument) in all open views."""
        self._action_libraries = load_action_libraries(actions)
        if select is not None:
            self.config.action_library = select
        self.function('setActionLibraries', [self._action_libraries, self.config.action_library])

    def set_templates(self, templates: str | None, label: str | None = None):
        """Use another templates folder (None: none)."""
        self._templates_dir = os.path.abspath(os.fspath(templates)) if templates else None
        if label is not None:
            self._templates_label = label
        self.reload_templates()

    def reload_templates(self):
        """Read the templates folder again and send it to all open views (e.g. after files changed on disk)."""
        self.function('updateTemplates', [self._template_manifest()])

    def _template_manifest(self) -> dict:
        label = self._templates_label
        if label is None:
            label = self._action_libraries[0]['label'] if self._action_libraries else 'Templates'
        return build_template_manifest(self._templates_dir, _TEMPLATES_LIBRARY_ID, label)

    # === METHODS ======================================================================================================
    def getConfiguration(self) -> dict:
        config = {**self.config}
        config['action_libraries'] = self._action_libraries
        config['templates'] = self._template_manifest()
        state = self._graph.serialize()
        if state['nodes']:
            config['full_state'] = state
        return config

    def handleEvent(self, message, sender=None) -> None:
        event = message.get('event')
        data = message.get('data', {})

        if event == 'play':
            yaml = data.get('yaml', '')
            file_path = data.get('file_path')
            for callback in self.callbacks.play:
                callback(widget=self, yaml=yaml, file_path=file_path)
        elif event == 'stop':
            for callback in self.callbacks.stop:
                callback(widget=self)
        elif event == 'mutation':
            # Apply mutation to canonical model, then broadcast to all frontends
            self._graph.apply_mutation(data)
            self.sendUpdate({'mutation': data}, important=True)
        elif event == 'state_changed':
            # Legacy fallback: full state dump from frontend (e.g. beforeunload)
            state = data.get('state')
            if state:
                try:
                    parsed = json.loads(state) if isinstance(state, str) else state
                    self._graph.load_state(
                        nodes=parsed.get('nodes', []),
                        edges=parsed.get('edges', []),
                        meta=parsed.get('meta', {}),
                        node_counter=parsed.get('nodeCounter', 0),
                    )
                except Exception:
                    pass

        # ── Delegated file operations ──────────────────────────────────────
        elif event == 'file_open':
            threading.Thread(target=self._handle_file_open, daemon=True).start()
        elif event == 'file_save':
            threading.Thread(target=self._handle_file_save, args=(data,), daemon=True).start()
        elif event == 'file_save_as':
            threading.Thread(target=self._handle_file_save_as, args=(data,), daemon=True).start()

        # ── Template management events ──────────────────────────────────────
        elif event == 'save_template':
            self._handle_save_template(data)
        elif event == 'delete_template':
            self._handle_delete_template(data)
        elif event == 'rename_template':
            self._handle_rename_template(data)
        elif event == 'create_folder':
            self._handle_create_folder(data)
        elif event == 'delete_folder':
            self._handle_delete_folder(data)
        elif event == 'rename_folder':
            self._handle_rename_folder(data)

    # === PYTHON EDITING API ===========================================================================================

    def add_node(self, node_type: str, x: float = 0, y: float = 0,
                 node_id: str | None = None, parent_id: str | None = None, **params) -> str:
        """Add a node programmatically. Returns the node ID."""
        if node_id is None:
            self._graph.node_counter += 1
            node_id = f'{node_type}_{self._graph.node_counter}'

        node = {
            'id': node_id,
            'type': node_type,
            'x': x,
            'y': y,
            'parentId': parent_id,
            'params': params if params else {},
        }

        mutation = {'mutation': 'add_node', 'data': {'node': node}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)
        return node_id

    # ------------------------------------------------------------------------------------------------------------------
    def remove_node(self, node_id: str):
        """Remove a node programmatically."""
        mutation = {'mutation': 'remove_node', 'data': {'id': node_id}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)

    # ------------------------------------------------------------------------------------------------------------------
    def update_node_params(self, node_id: str, **params):
        """Update parameters of a node."""
        mutation = {'mutation': 'update_node_params', 'data': {'id': node_id, 'params': params}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)

    # ------------------------------------------------------------------------------------------------------------------
    def add_edge(self, from_id: str, from_port: str, to_id: str) -> str:
        """Add an edge. Returns the edge ID."""
        edge_id = f'edge_{from_id}_{from_port}_{to_id}'
        edge = {'id': edge_id, 'from': from_id, 'fromPort': from_port, 'to': to_id, 'mapping': None}
        mutation = {'mutation': 'add_edge', 'data': {'edge': edge}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)
        return edge_id

    # ------------------------------------------------------------------------------------------------------------------
    def remove_edge(self, edge_id: str):
        """Remove an edge."""
        mutation = {'mutation': 'remove_edge', 'data': {'id': edge_id}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)

    # ------------------------------------------------------------------------------------------------------------------
    def set_variable(self, name: str, value):
        """Set an experiment variable."""
        existing = self._graph.meta.get('variables', {})
        mut_type = 'update_variable' if name in existing else 'add_variable'
        mutation = {'mutation': mut_type, 'data': {'name': name, 'value': value}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)

    # ------------------------------------------------------------------------------------------------------------------
    def set_meta(self, field: str, value):
        """Set an experiment metadata field (id, description, timeout)."""
        mutation = {'mutation': 'update_meta', 'data': {'field': field, 'value': value}, 'source': '__python__'}
        self._graph.apply_mutation(mutation)
        self.sendUpdate({'mutation': mutation}, important=True)

    # ------------------------------------------------------------------------------------------------------------------
    def load_experiment(self, yaml_string: str):
        """Load an experiment YAML into the designer.

        Parses the YAML, updates the canonical model, and broadcasts to all frontends.
        """
        self.function('loadExperiment', [yaml_string])

    # ------------------------------------------------------------------------------------------------------------------
    def get_graph_state(self) -> dict:
        """Get the current graph state as a serializable dict."""
        return self._graph.serialize()

    # ------------------------------------------------------------------------------------------------------------------
    def set_mode(self, mode: str):
        """Switch between 'edit' and 'playback' mode."""
        self.function('setMode', [mode])
        if mode == 'edit':
            self.function('clearActionStates', [])

    # ------------------------------------------------------------------------------------------------------------------
    def set_action_state(self, action_id: str, state: str):
        """Set the visual state of a single action node.

        States: 'normal', 'active', 'highlighted', 'dimmed', 'completed', 'error'
        """
        self.function('setActionState', [action_id, state])

    # ------------------------------------------------------------------------------------------------------------------
    def set_action_states(self, states: dict):
        """Bulk-set visual states for multiple action nodes."""
        self.function('setActionStates', [states])

    # ------------------------------------------------------------------------------------------------------------------
    def clear_action_states(self):
        """Reset all action node visual states to normal."""
        self.function('clearActionStates', [])

    # === RUNNER CONNECTION =============================================================================

    def run(self, runner_or_experiment):
        """Attach a running experiment for playback tracking.

        Accepts an ExperimentRunner or an Experiment wrapper. The widget enters
        playback mode, dims all actions, and tracks progress via the runner's
        events. The caller is responsible for driving the step loop.

        The experiment YAML should already be loaded in the frontend (via
        load_experiment() or designed by the user). This method does NOT
        reload the graph — it only attaches the runner for state tracking.
        """
        # Accept Experiment wrapper — unwrap to get the runner
        runner = getattr(runner_or_experiment, 'runner', runner_or_experiment)
        self.connect_runner(runner)

    # ------------------------------------------------------------------------------------------------------------------
    def connect_runner(self, runner):
        """Connect an experiment runner for automatic playback state tracking.

        The runner is duck-typed (BilboLab's ExperimentRunner fits): it needs ``definition.actions`` (action
        definitions with ``id``, ``sub_actions``, ``then_actions``, ``else_actions``), ``action_instances``
        ({id: object with ``status``}, status RUNNING/COMPLETED/ERROR by name) and ``events.action_started``,
        ``events.action_finished``, ``events.finished`` with ``callbacks.set.register/remove``.

        Registers directly on the runner's event callbacks (synchronous, inline)
        so that even instant actions (like log) are correctly tracked as 'active'
        before they complete.

        Args:
            runner: An ExperimentRunner instance (initialized or not yet initialized).
        """
        # Disconnect any previous runner
        if self._runner is not None:
            self.disconnect_runner()

        self._runner = runner

        # Collect all action IDs recursively from the definition
        self._runner_action_ids = set(self._collect_definition_ids(runner.definition.actions))

        # Enter playback mode and dim all actions
        self.set_mode('playback')
        self.set_action_states({aid: 'dimmed' for aid in self._runner_action_ids})

        # Register directly on event callbacks (synchronous — fires inline during event.set())
        runner.events.action_started.callbacks.set.register(self._on_runner_action_started)
        runner.events.action_finished.callbacks.set.register(self._on_runner_action_finished)
        runner.events.finished.callbacks.set.register(self._on_runner_finished)

        # Sync any actions that started or finished before we registered callbacks
        # (e.g. when runner.initialize() was called before widget.run())
        for action_id, instance in runner.action_instances.items():
            if _status_name(instance.status) in ('RUNNING', 'COMPLETED', 'ERROR'):
                base_id = self._resolve_base_id(action_id)
                if base_id:
                    self.set_action_state(base_id, self._status_to_state(instance.status))

    # ------------------------------------------------------------------------------------------------------------------
    def disconnect_runner(self):
        """Disconnect the experiment runner and return to edit mode."""
        runner = self._runner
        if runner is not None:
            runner.events.action_started.callbacks.set.remove(self._on_runner_action_started)
            runner.events.action_finished.callbacks.set.remove(self._on_runner_action_finished)
            runner.events.finished.callbacks.set.remove(self._on_runner_finished)
        self._runner = None
        self._runner_action_ids = set()
        self.clear_action_states()
        if not self.config.get('read_only'):
            self.set_mode('edit')

    # ------------------------------------------------------------------------------------------------------------------
    def _resolve_base_id(self, action_id):
        """Map a runner action ID (possibly a loop iteration like 'x_iter0') to a designer node ID."""
        if action_id in self._runner_action_ids:
            return action_id
        m = _ITER_RE.match(action_id)
        if m:
            base_id = m.group(1)
            if base_id in self._runner_action_ids:
                return base_id
        return None

    # ------------------------------------------------------------------------------------------------------------------
    def _on_runner_action_started(self, data=None, flags=None, **kwargs):
        """Called synchronously when an action starts — set it to 'active'."""
        action_id = flags.get('id') if flags else None
        if not action_id:
            return
        base_id = self._resolve_base_id(action_id)
        if base_id:
            self.set_action_state(base_id, 'active')

    # ------------------------------------------------------------------------------------------------------------------
    def _on_runner_action_finished(self, data=None, flags=None, **kwargs):
        """Called synchronously when an action finishes — set it to 'completed'."""
        action_id = flags.get('id') if flags else None
        if not action_id:
            return
        base_id = self._resolve_base_id(action_id)
        if base_id:
            instance = self._runner.action_instances.get(action_id) if self._runner else None
            state = self._status_to_state(instance.status) if instance else 'completed'
            self.set_action_state(base_id, state)

    # ------------------------------------------------------------------------------------------------------------------
    def _on_runner_finished(self, data=None, **kwargs):
        """Called when the experiment finishes."""
        action_ids = list(self._runner_action_ids)
        if action_ids:
            self.set_action_states({a: 'completed' for a in action_ids})

        def _cleanup():
            _time.sleep(1.0)
            self.disconnect_runner()
        threading.Thread(target=_cleanup, daemon=True).start()

    # ------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _collect_definition_ids(actions):
        """Recursively collect action IDs from ActionDefinition list."""
        ids = []
        for action in actions:
            if action.id:
                ids.append(action.id)
            if action.sub_actions:
                ids.extend(ExperimentDesignerWidget._collect_definition_ids(action.sub_actions))
            if action.then_actions:
                ids.extend(ExperimentDesignerWidget._collect_definition_ids(action.then_actions))
            if action.else_actions:
                ids.extend(ExperimentDesignerWidget._collect_definition_ids(action.else_actions))
        return ids

    # ------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _status_to_state(status):
        """Map an action status (an enum member or its name) to designer widget visual state string."""
        return {'RUNNING': 'active', 'COMPLETED': 'completed', 'ERROR': 'error'}.get(_status_name(status), 'dimmed')

    # === FILE OPERATIONS (delegated from frontend) ======================================================================

    @property
    def current_file_path(self) -> str | None:
        """The absolute path of the currently open experiment file, or None."""
        return self._current_file_path

    def _handle_file_open(self):
        """Open a native file picker and send the content back to the frontend."""
        initial_dir = os.path.dirname(self._current_file_path) if self._current_file_path else None
        path = pick_file(
            title="Open Experiment",
            initial_dir=initial_dir,
            allowed_extensions=['.yaml', '.yml'],
        )
        if path is None:
            return

        try:
            with open(path, 'r') as f:
                yaml_content = f.read()
        except Exception as e:
            self.logger.error(f"Failed to read file: {e}")
            return

        self._current_file_path = os.path.abspath(path)
        filename = os.path.basename(path)
        self.sendUpdate({'file_content': {'yaml': yaml_content, 'filename': filename, 'file_path': self._current_file_path}})

    def _handle_file_save(self, data: dict):
        """Write YAML to the tracked file path, or fall back to save-as."""
        yaml_content = data.get('yaml', '')

        # Use file_path from frontend (per-tab) if available, fall back to Python-tracked path
        save_path = data.get('file_path') or self._current_file_path

        # Safety: refuse to overwrite an existing file with empty/trivial content.
        # This prevents data loss when the widget is recreated with stale tab state.
        if save_path and os.path.isfile(save_path):
            stripped = yaml_content.strip()
            if not stripped or 'actions:' not in stripped:
                self.logger.warning(
                    f"Refusing to save empty experiment to '{save_path}' — "
                    f"content has no actions. Use Save As to explicitly create a new file."
                )
                return

        if not save_path:
            self._handle_file_save_as(data)
            return

        try:
            with open(save_path, 'w') as f:
                f.write(yaml_content)
        except Exception as e:
            self.logger.error(f"Failed to save file: {e}")
            return

        self._current_file_path = save_path
        filename = os.path.basename(save_path)
        self.sendUpdate({'file_saved': {'filename': filename, 'file_path': save_path}})

    def _handle_file_save_as(self, data: dict):
        """Open a native save dialog and write the YAML."""
        yaml_content = data.get('yaml', '')
        suggested_name = data.get('suggestedName', 'experiment.yaml')
        # Use frontend-provided file_path for initial directory, fall back to Python-tracked path
        frontend_path = data.get('file_path')
        ref_path = frontend_path or self._current_file_path
        initial_dir = os.path.dirname(ref_path) if ref_path else None

        path = save_file(
            title="Save Experiment",
            initial_dir=initial_dir,
            suggested_name=suggested_name,
            allowed_extensions=['.yaml', '.yml'],
        )
        if path is None:
            return

        # Ensure .yaml extension
        if not path.endswith(('.yaml', '.yml')):
            path += '.yaml'

        try:
            with open(path, 'w') as f:
                f.write(yaml_content)
        except Exception as e:
            self.logger.error(f"Failed to save file: {e}")
            return

        self._current_file_path = os.path.abspath(path)
        filename = os.path.basename(path)
        self.sendUpdate({'file_saved': {'filename': filename, 'file_path': self._current_file_path}})

    # === TEMPLATE MANAGEMENT ==========================================================================================
    def _template_path(self, *names) -> str | None:
        """Path inside the templates folder for checked names (no path separators), or None."""
        if not self._templates_dir:
            self.logger.warning("No templates folder: give the widget templates=<folder> to save templates")
            return None
        for name in names:
            if not name or not _NAME_RE.match(name):
                self.logger.warning(f"Invalid template or folder name: '{name}'")
                return None
        return os.path.join(self._templates_dir, *names)

    def _send_manifest_update(self):
        self.reload_templates()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_save_template(self, data: dict):
        """Save YAML as a template. data: {folder, id, yaml, description?}"""
        folder = (data.get('folder') or '').strip()
        template_id = (data.get('id') or '').strip()
        yaml_content = data.get('yaml', '')
        description = (data.get('description') or '').strip()

        if not folder or not template_id or not yaml_content:
            self.logger.warning("save_template: missing folder, id, or yaml")
            return
        folder_path = self._template_path(folder)
        if folder_path is None or self._template_path(folder, template_id) is None:
            return

        # Replace or insert the experiment id in the YAML to match the template id
        yaml_content = re.sub(r'^id:\s*.*$', f'id: {template_id}', yaml_content, count=1, flags=re.MULTILINE)
        if not re.search(r'^id:', yaml_content, re.MULTILINE):
            yaml_content = f'id: {template_id}\n' + yaml_content

        # Replace or insert description if provided
        if description:
            if re.search(r'^description:\s*', yaml_content, re.MULTILINE):
                yaml_content = re.sub(r'^description:\s*.*$', lambda m: f'description: {description}',
                                      yaml_content, count=1, flags=re.MULTILINE)
            else:
                yaml_content = re.sub(r'^(id:\s*.*)$', lambda m: f'{m.group(1)}\ndescription: {description}',
                                      yaml_content, count=1, flags=re.MULTILINE)

        os.makedirs(folder_path, exist_ok=True)
        file_path = os.path.join(folder_path, f'{template_id}.yaml')
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(yaml_content)
            _logger.info(f"Saved template '{template_id}' to {file_path}")
        except Exception as e:
            _logger.error(f"Failed to save template: {e}")
            return

        self._send_manifest_update()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_delete_template(self, data: dict):
        """Delete a template. data: {folder, id}"""
        base = self._template_path(data.get('folder'), data.get('id'))
        if base is None:
            return
        try:
            for ext in ('.yaml', '.yml'):
                if os.path.isfile(base + ext):
                    os.remove(base + ext)
                    _logger.info(f"Deleted template {base + ext}")
                    break
        except Exception as e:
            _logger.error(f"Failed to delete template: {e}")
            return
        self._send_manifest_update()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_rename_template(self, data: dict):
        """Rename a template. data: {folder, old_id, new_id}"""
        folder = data.get('folder')
        old_base = self._template_path(folder, data.get('old_id'))
        new_base = self._template_path(folder, (data.get('new_id') or '').strip())
        if old_base is None or new_base is None:
            return
        try:
            for ext in ('.yaml', '.yml'):
                if os.path.isfile(old_base + ext):
                    os.rename(old_base + ext, new_base + ext)
                    _logger.info(f"Renamed template '{data.get('old_id')}' to '{data.get('new_id')}'")
                    break
        except Exception as e:
            _logger.error(f"Failed to rename template: {e}")
            return
        self._send_manifest_update()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_create_folder(self, data: dict):
        """Create a template folder. data: {folder}"""
        folder_path = self._template_path((data.get('folder') or '').strip())
        if folder_path is None:
            return
        os.makedirs(folder_path, exist_ok=True)
        _logger.info(f"Created template folder {folder_path}")
        self._send_manifest_update()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_delete_folder(self, data: dict):
        """Delete a template folder and all its contents. data: {folder}"""
        folder_path = self._template_path(data.get('folder'))
        if folder_path is None or not os.path.isdir(folder_path):
            return
        try:
            shutil.rmtree(folder_path)
            _logger.info(f"Deleted template folder {folder_path}")
        except Exception as e:
            _logger.error(f"Failed to delete folder: {e}")
            return
        self._send_manifest_update()

    # ------------------------------------------------------------------------------------------------------------------
    def _handle_rename_folder(self, data: dict):
        """Rename a template folder. data: {old_name, new_name}"""
        old_path = self._template_path(data.get('old_name'))
        new_path = self._template_path((data.get('new_name') or '').strip())
        if old_path is None or new_path is None:
            return
        try:
            if os.path.isdir(old_path) and not os.path.exists(new_path):
                os.rename(old_path, new_path)
                _logger.info(f"Renamed template folder '{data.get('old_name')}' to '{data.get('new_name')}'")
        except Exception as e:
            _logger.error(f"Failed to rename folder: {e}")
            return
        self._send_manifest_update()
