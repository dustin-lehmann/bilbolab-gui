"""
The graphical editor for layout files.

    python -m bilbolab_gui.design edit robot.gui.yaml

It opens the layout as a normal GUI with an editing panel next to it: drag and resize widgets on the grid, add them
from a palette, change their options, add pages and categories. Saving writes the layout file and, if wanted, the
Python files that go with it (see `bilbolab_gui.design.generate`).

How it works: the layout stays what it is in the file, a structure of dicts and lists (`Design.data`). The browser
sends each change as a small action; `Editor` applies it to that structure and rebuilds the widgets whose entry
changed. The browser never changes anything by itself, it only shows the state it is sent.
"""
from __future__ import annotations

import copy
import inspect
import json
import os
import re
import threading
import time
from typing import Any

import yaml

from bilbolab_gui import design as design_module
from bilbolab_gui.design import Design, DesignError, GRID_KEYS, RESERVED
from bilbolab_gui.lib.objects import grid
from bilbolab_gui.lib.utilities import check_id
from bilbolab_gui.utils.logging_utils import Logger

_logger = Logger('GUI designer', 'INFO')

# The palette: {group: [widget types]}
GROUPS = {
    'Buttons': ['Button', 'MultiStateButton', 'ConfirmButton'],
    'Inputs': ['SliderWidget', 'ClassicSliderWidget', 'RotaryDialWidget', 'MultiSelectWidget', 'CheckboxWidget',
               'InputWidget', 'JoystickWidget'],
    'Displays': ['TextWidget', 'DigitalNumberWidget', 'SparklineNumber', 'DigitalClockWidget', 'StatusWidget',
                 'LineScrollWidget', 'UpdatableImageWidget'],
    'Indicators': ['CircleIndicator', 'LoadingIndicator', 'ProgressIndicator', 'BatteryIndicatorWidget',
                   'ConnectionIndicator', 'InternetIndicator', 'NetworkIndicator', 'JoystickIndicator'],
    'Layout': ['Grid', 'Stack', 'Tabs', 'Collapsible'],
    'Tables and logs': ['Table', 'LogViewer', 'Timeline', 'StateMachineWidget'],
    'Plots': ['RT_Plot_Widget', 'LinePlotWidget'],
}

# Size of a new widget in cells (width, height) on the default page grid of 18 x 50; scaled for other grids
GROUP_SIZES = {'Buttons': (6, 3), 'Inputs': (12, 3), 'Displays': (10, 3), 'Indicators': (4, 2), 'Layout': (16, 8),
               'Tables and logs': (20, 8), 'Plots': (20, 9)}
SIZES = {'JoystickWidget': (8, 8), 'RotaryDialWidget': (6, 6), 'CheckboxWidget': (8, 2), 'TextWidget': (10, 2),
         'CircleIndicator': (2, 2), 'InputWidget': (10, 2), 'MultiSelectWidget': (10, 2), 'StatusWidget': (10, 5),
         'LineScrollWidget': (16, 6), 'UpdatableImageWidget': (12, 8)}

# Options a new widget of a type starts with
NEW = {
    'Button': {'text': 'Button'},
    'ConfirmButton': {'text': 'Confirm'},
    'MultiStateButton': {'states': ['OFF', 'ON'], 'title': 'Mode'},
    'TextWidget': {'text': 'Text'},
    'SliderWidget': {'title': 'Slider', 'min_value': 0, 'max_value': 100, 'value': 50},
    'ClassicSliderWidget': {'title': 'Slider', 'min_value': 0, 'max_value': 100, 'value': 50},
    'RotaryDialWidget': {'title': 'Dial', 'min_value': 0, 'max_value': 100, 'value': 50},
    'MultiSelectWidget': {'title': 'Select', 'value': 'a',
                          'options': {'a': {'label': 'A'}, 'b': {'label': 'B'}}},
    'CheckboxWidget': {'title': 'Checkbox', 'value': False},
    'InputWidget': {'title': 'Input', 'value': ''},
    'DigitalNumberWidget': {'title': 'Number', 'value': 0},
    'SparklineNumber': {'title': 'Number', 'value': 0},
    'StatusWidget': {'elements': {'a': {'label': 'A', 'status': 'OK', 'color': [0.1, 0.7, 0.2]},
                                  'b': {'label': 'B', 'status': 'Waiting', 'color': [0.8, 0.7, 0.1]}}},
    'ProgressIndicator': {'value': 0.4},
    'BatteryIndicatorWidget': {'value': 0.8},
    'Grid': {'rows': 2, 'columns': 2},
    'Collapsible': {'title': 'Section'},
    'StateMachineWidget': {'states': {'idle': 'Idle', 'run': 'Run'}, 'transitions': [['idle', 'run']]},
}

# The options of a type that are shown at once in the editor; the others are behind "All options"
MAIN = {
    'Button': ['text', 'color', 'text_color', 'font_size', 'icon'],
    'ConfirmButton': ['text', 'color', 'text_color', 'font_size', 'confirm_text', 'confirm_time'],
    'MultiStateButton': ['title', 'states', 'current_state', 'color', 'font_size'],
    'SliderWidget': ['title', 'min_value', 'max_value', 'increment', 'value', 'color', 'direction',
                     'continuousUpdates'],
    'ClassicSliderWidget': ['title', 'min_value', 'max_value', 'increment', 'value', 'title_position',
                            'valuePosition', 'continuousUpdates'],
    'RotaryDialWidget': ['title', 'min_value', 'max_value', 'increment', 'value', 'dialColor', 'continuousUpdates'],
    'MultiSelectWidget': ['title', 'options', 'value', 'title_position', 'color'],
    'CheckboxWidget': ['title', 'value', 'title_position', 'color'],
    'InputWidget': ['title', 'value', 'datatype', 'title_position', 'inputFieldWidth'],
    'JoystickWidget': ['title', 'fixed_axis', 'return_to_center', 'show_values', 'continuous_updates', 'deadzone'],
    'TextWidget': ['text', 'title', 'font_size', 'horizontal_alignment', 'vertical_alignment', 'color',
                   'text_color'],
    'DigitalNumberWidget': ['title', 'value', 'min_value', 'max_value', 'increment', 'unit', 'show_unused_digits',
                            'color', 'value_color'],
    'SparklineNumber': ['title', 'value', 'min_value', 'max_value', 'increment', 'unit', 'show_unused_digits',
                        'history', 'sparkline_color'],
    'DigitalClockWidget': ['display_format', 'running', 'color', 'text_color'],
    'StatusWidget': ['title', 'elements', 'font_size'],
    'LineScrollWidget': ['font_size', 'include_time_stamp', 'max_lines'],
    'UpdatableImageWidget': ['title', 'fit', 'clickable'],
    'CircleIndicator': ['color', 'size', 'blinking', 'blinking_frequency'],
    'LoadingIndicator': ['color', 'size', 'thickness', 'speed', 'spinning'],
    'ProgressIndicator': ['title', 'value', 'label', 'direction', 'color', 'thickness'],
    'BatteryIndicatorWidget': ['value', 'voltage', 'show', 'thresholds'],
    'ConnectionIndicator': ['value', 'color'],
    'InternetIndicator': ['available'],
    'NetworkIndicator': ['available'],
    'JoystickIndicator': ['available'],
    'Grid': ['rows', 'columns', 'title', 'show_title', 'gap', 'border_color', 'background_color'],
    'Stack': ['direction', 'gap', 'padding', 'scroll'],
    'Tabs': ['bar_position', 'bar_style', 'show_bar'],
    'Collapsible': ['title', 'collapsed', 'header_height'],
    'Table': ['title', 'title_font_size'],
    'LogViewer': ['title', 'max_entries', 'min_level', 'show_source', 'newest_first'],
    'Timeline': ['title', 'window', 'max_items'],
    'StateMachineWidget': ['states', 'transitions', 'current', 'orientation'],
    'RT_Plot_Widget': ['plot_config'],
    'LinePlotWidget': ['plot_config'],
}

# How children are placed in a type that holds widgets: 'grid' (row, column, ...) or 'node' (the `place` options)
PLACE_OPTIONS = {'Stack': ['size', 'grow'], 'Tabs': ['title'], 'Collapsible': []}

# The fixed areas around the pages, as keys of the layout: the top bar of a category (one row of 20 cells) and the
# bottom areas (of the GUI: always visible; of a category: while it is open)
AREAS = ('bottom_group', 'headbar')
HEADBAR_SIZE = (1, 20)
DEFAULT_BOTTOM_SIZE = [3, 3]

UNDO_LIMIT = 200


def _plain(value: Any) -> Any:
    """A value as it can be sent to the browser and written to a file, or None if it cannot."""
    try:
        return json.loads(json.dumps(value))
    except (TypeError, ValueError):
        return None


def _descriptions() -> dict:
    """What the options of each widget mean: the texts the widget reference is generated from."""
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, 'widget_descriptions.json'),
                 os.path.join(here, '..', 'tools', 'widget_descriptions.json')):
        if os.path.exists(path):
            try:
                with open(path, encoding='utf-8') as file:
                    return json.load(file)
            except (OSError, ValueError):
                pass
    return {}


def catalog() -> list[dict]:
    """The widget types of the palette with their options, defaults and descriptions."""
    types = design_module.widget_types()
    texts = _descriptions()
    common = (texts.get('_common') or {}).get('options') or {}
    listed = {name: group for group, names in GROUPS.items() for name in names}
    for name, cls in design_module._extra_types.items():  # widgets a project registered itself
        listed.setdefault(name, 'Your own')

    entries = []
    for name, group in listed.items():
        cls = types.get(name)
        if cls is None:
            continue
        start = copy.deepcopy(NEW.get(name, {}))
        try:
            sample = design_module._make_widget({'id': 'sample', 'type': name, **start}, 'catalog')
        except Exception as e:  # a type that cannot be made without more is left out of the palette
            _logger.debug(f"{name} is not in the palette: {e}")
            continue

        info = texts.get(name, {})
        described = {**common, **(info.get('constructor') or {}), **(info.get('options') or {})}
        options = {}
        parameters = list(inspect.signature(cls.__init__).parameters.values())[2:]
        for parameter in parameters:  # what the constructor takes besides the id
            if parameter.kind in (parameter.VAR_KEYWORD, parameter.VAR_POSITIONAL):
                continue
            if parameter.name in ('config', 'callback', 'child', 'target', 'babylon', 'validator', 'on_play', 'on_stop'):
                continue
            default = None if parameter.default is inspect.Parameter.empty else _plain(parameter.default)
            options[parameter.name] = default
        config = getattr(sample, 'config', None)
        defaults = getattr(type(config), 'defaults', None)
        try:
            config_defaults = dict(type(config)().__dict__) if defaults else dict(config or {})
        except Exception:
            config_defaults = {}
        for key, value in config_defaults.items():
            if key.startswith('_') or key in ('id', 'type', 'context_menu') or key in RESERVED:
                continue
            # the default of the class, not the value this sample was made with
            options.setdefault(key, None if key in start else _plain(value))

        events = [event for event in design_module.callback_names(sample) if event != 'first_built']
        try:
            sample.onDelete()  # some widgets start something of their own (the map: a server)
        except Exception:
            pass

        width, height = SIZES.get(name, GROUP_SIZES.get(group, (8, 3)))
        container = None
        if hasattr(sample, 'addWidget'):
            container = 'grid'
        elif hasattr(sample, 'add'):
            container = 'node'
        entries.append({
            'type': name,
            'group': group,
            'summary': info.get('summary', ''),
            'options': [{'name': key, 'default': value, 'description': described.get(key, '')}
                        for key, value in options.items()],
            'main': [key for key in MAIN.get(name, []) if key in options],
            'size': [width, height],
            'container': container,
            'place': PLACE_OPTIONS.get(name, []),
            'events': events,
        })
    return entries


# === EDITOR ===========================================================================================================
class Editor:
    """
    A layout file opened for editing: `Editor('robot.gui.yaml').run()`.

    The file is created with one empty page if it does not exist.
    """

    def __init__(self, path: str, **gui_arguments):
        if not os.path.exists(path):
            name = design_module._name(os.path.basename(path).split('.')[0]) or 'gui'
            Design({'gui': {'id': name},
                    'categories': [{'id': 'main', 'name': 'Main', 'icon': 'M',
                                    'pages': [{'id': 'home', 'name': 'Home', 'widgets': []}]}]}).write(path)
        self.design = Design.read(path)
        self.gui = self.design.build(**gui_arguments)
        self.gui._design_editor = self
        self.gui.allow_multiple_instances = True  # a page that reloads connects before the old one is gone
        self._reload = False  # the options of the GUI changed: the browsers have to load the page again
        self._applied_options = copy.deepcopy((self.design.data.get('gui') or {}).get('options') or {})

        self.catalog = catalog()
        self.types = {entry['type']: entry for entry in self.catalog}
        self.generate = True  # also write the Python files when saving
        self.dirty = False
        self._built = copy.deepcopy(self.design.data)  # the layout the GUI shows at the moment
        self._undo: list[dict] = []
        self._redo: list[dict] = []
        self._lock = threading.RLock()

    # === METHODS ======================================================================================================
    def run(self):
        """Start the editor and stay in it until the program is stopped."""
        self.gui.start()
        try:
            while True:
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass

    # ------------------------------------------------------------------------------------------------------------------
    def handle(self, message: dict, sender=None):
        """An action from the browser: apply it, then tell every browser what the layout is now."""
        action = message.get('action')
        note, error, select = None, None, message.get('select')
        with self._lock:
            try:
                handler = getattr(self, f'_do_{action}', None)
                if handler is None:
                    raise DesignError(f"Unknown editor action '{action}'")
                if action in ('undo', 'redo', 'save', 'options', 'hello'):
                    result = handler(message)
                else:
                    result = self._change(lambda: handler(message))
                if isinstance(result, dict):
                    note, select = result.get('note', note), result.get('select', select)
            except DesignError as e:
                error = str(e)
            except Exception as e:  # never let a wrong action take the editor down
                _logger.error(f"Editor action {action} failed: {e}")
                error = f'{type(e).__name__}: {e}'
        self.sendState(note=note, error=error, select=select, catalog=action == 'hello')

    # ------------------------------------------------------------------------------------------------------------------
    def sendState(self, client=None, note=None, error=None, select=None, catalog=False):
        with self._lock:
            state = {
                'file': os.path.basename(self.design.path),
                'data': self.design.data,
                'pages': self._pages(),
                'handlers': self._handlers(),
                'dirty': self.dirty,
                'can_undo': bool(self._undo),
                'can_redo': bool(self._redo),
                'generate': self.generate,
                'grid': [int(self.gui.settings.rows), int(self.gui.settings.columns)],
                'areas': {'bottom': list(self.gui.options.get('bottom_group_size') or DEFAULT_BOTTOM_SIZE),
                          'headbar': list(HEADBAR_SIZE)},
                'reload': self._reload,
                'note': note,
                'error': error,
                'select': select,
            }
            if catalog:
                state['catalog'] = self.catalog
            if client is None:
                self._reload = False
        self.gui.function('design', state, spread_args=False, client=client)

    # === PRIVATE METHODS ==============================================================================================
    def _change(self, mutate):
        """Run a change of the layout. If the GUI cannot be built from the result, the change is taken back."""
        before = copy.deepcopy(self.design.data)
        try:
            result = mutate()
            self._sync()
        except Exception:
            self.design.data = before
            self._sync(everything=True)
            raise
        if self.design.data != before:
            self._undo.append(before)
            del self._undo[:-UNDO_LIMIT]
            self._redo.clear()
            self.dirty = True
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _sync(self, everything: bool = False):
        """Bring the GUI in line with the layout: rebuild the widgets whose entry changed, or everything."""
        old, new = self._built, self.design.data

        def structure(data):
            def categories(entries):
                return [({key: value for key, value in category.items()
                          if key not in ('pages', 'categories', 'headbar', 'bottom_group')},
                         [{key: value for key, value in page.items() if key != 'widgets'}
                          for page in category.get('pages') or []],
                         categories(category.get('categories')))
                        for category in entries or []]

            return categories(data.get('categories'))

        if ((new.get('gui') or {}).get('options') or {}) != self._applied_options:
            self._apply_gui_options()
            everything = True

        if everything or structure(old) != structure(new):
            for category in list(self.gui.categories.values()):
                self.gui.removeCategory(category)
            for widget in list(self.gui.bottom_group.objects.values()):
                self.gui.bottom_group.removeWidget(widget)
            self._built = {}
            design_module.populate(self.gui, new)
        else:
            self._sync_widgets(self.gui.bottom_group, old.get('bottom_group'), new.get('bottom_group'), 'bottom')
            self._sync_categories(self.gui, old.get('categories'), new.get('categories'), '')
        self.gui._pending_bindings = []  # the editor shows the layout, it does not run it
        self._built = copy.deepcopy(new)

    # ------------------------------------------------------------------------------------------------------------------
    def _apply_gui_options(self):
        """
        Take over the options of the GUI from the layout (the size of the bottom areas, ...). The browser reads
        them only when the page loads, so the browsers are told to load it again.
        """
        import dataclasses
        from bilbolab_gui.gui import GUISettings
        from bilbolab_gui.utils.dataclass_utils import from_dict_auto
        from bilbolab_gui.widgets import Widget_Group

        gui = self.gui
        options = (self.design.data.get('gui') or {}).get('options') or {}
        try:
            settings = from_dict_auto(GUISettings, options)
        except Exception as e:
            raise DesignError(f'gui options: {e}') from None
        if settings.name is None:
            settings.name = gui.id
        gui.settings = settings
        gui.options = dataclasses.asdict(settings)
        rows, columns = gui.options.get('bottom_group_size') or DEFAULT_BOTTOM_SIZE
        gui.bottom_group = Widget_Group('bottom_group', rows=rows, columns=columns, border=False, border_width=0,
                                        title_bottom_border=False, title='')
        gui.bottom_group.parent = gui
        self._applied_options = copy.deepcopy(options)
        self._reload = True

    # ------------------------------------------------------------------------------------------------------------------
    def _sync_categories(self, parent, old, new, where):
        for old_spec, new_spec in zip(old or [], new or []):
            category = parent.categories[str(new_spec['id'])]
            here = f"{where}/{category.id}".lstrip('/')
            self._sync_widgets(category.headbar, old_spec.get('headbar'), new_spec.get('headbar'), f'{here}/headbar')
            if category.bottom_group is not None:
                self._sync_widgets(category.bottom_group, old_spec.get('bottom_group'), new_spec.get('bottom_group'),
                                   f'{here}/bottom')
            for old_page, new_page in zip(old_spec.get('pages') or [], new_spec.get('pages') or []):
                page = category.pages[str(new_page['id'])]
                self._sync_widgets(page, old_page.get('widgets'), new_page.get('widgets'), f'{here}/{page.id}')
            self._sync_categories(category, old_spec.get('categories'), new_spec.get('categories'), here)

    # ------------------------------------------------------------------------------------------------------------------
    def _sync_widgets(self, parent, old, new, where):
        old = {str(spec.get('id')): spec for spec in old or []}
        ids = [str(spec.get('id')) for spec in new or []]
        if len(set(ids)) != len(ids):
            raise DesignError(f"{where}: two widgets have the same id")
        changed = [spec for spec in new or [] if old.get(str(spec.get('id'))) != spec]
        kept = {str(spec.get('id')) for spec in new or []} - {str(spec.get('id')) for spec in changed}
        for widget_id in old:
            if widget_id not in kept and widget_id in parent.objects:
                parent.removeWidget(parent.objects[widget_id])
        design_module.place(self.gui, parent, changed, where)

    # ------------------------------------------------------------------------------------------------------------------
    def _pages(self) -> dict:
        """Where the entry of each page is in the layout, {uid of the page in the browser: pointer}."""
        pages = {}

        def walk(entries, parent, pointer):
            for i, spec in enumerate(entries or []):
                category = parent.categories.get(str(spec.get('id')))
                if category is None:
                    continue
                for j, page_spec in enumerate(spec.get('pages') or []):
                    page = category.pages.get(str(page_spec.get('id')))
                    if page is not None:
                        pages[page.uid] = pointer + [i, 'pages', j]
                walk(spec.get('categories'), category, pointer + [i, 'categories'])

        walk(self.design.data.get('categories'), self.gui, ['categories'])
        return pages

    # ------------------------------------------------------------------------------------------------------------------
    def _handlers(self) -> dict:
        """The functions a program can have for each widget, {path of the widget: [function names]}."""
        widgets = [(path, widget) for path, widget in design_module._walk(self.gui)]
        names = design_module._handler_names(widgets)
        result = {}
        for path, widget in widgets:
            for callback in design_module.callback_names(widget):
                if callback == 'first_built':
                    continue
                # the shortest name that means only this widget, as the generated program uses it
                name = next((candidate for length in range(1, len(path) + 1)
                             if len(names[candidate := f"on_{design_module._name('_'.join(path[-length:]))}_{callback}"]) == 1),
                            None)
                if name:
                    result.setdefault('/'.join(path), []).append(name)
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _get(self, pointer: list):
        node = self.design.data
        try:
            for key in pointer or []:
                node = node[key]
        except (KeyError, IndexError, TypeError):
            raise DesignError('That part of the layout no longer exists') from None
        return node

    # ------------------------------------------------------------------------------------------------------------------
    def _all_ids(self) -> set:
        return {path[-1] for path, _ in self.design.widgets()}

    # ------------------------------------------------------------------------------------------------------------------
    def _new_id(self, type_name: str) -> str:
        base = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', type_name.replace('Widget', '').replace('_', '')).lower()
        base = base.strip('_') or 'widget'
        taken = self._all_ids()
        number = 1
        while f'{base}{number}' in taken:
            number += 1
        return f'{base}{number}'

    # ------------------------------------------------------------------------------------------------------------------
    def _grid_of(self, pointer: list, area: str = 'widgets') -> tuple[int, int] | None:
        """
        (rows, columns) of the place an entry gives its widgets: a page, a grid, or (with `area`) the top bar or
        bottom area of a category or of the GUI. None if the entry places its children otherwise.
        """
        owner = self._get(pointer)
        if area == 'headbar':
            return HEADBAR_SIZE
        if area == 'bottom_group':
            if not pointer:
                size = ((owner.get('gui') or {}).get('options') or {}).get('bottom_group_size') or DEFAULT_BOTTOM_SIZE
            else:
                size = owner.get('bottom_group_size')
                if not size:
                    raise DesignError('This category has no bottom area yet: give it a size first')
            return int(size[0]), int(size[1])
        if len(pointer) >= 2 and pointer[-2] == 'pages':
            size = owner.get('grid_size')
            if size:
                return int(size[0]), int(size[1])
            return int(self.gui.settings.rows), int(self.gui.settings.columns)
        entry = self.types.get(str(owner.get('type')))
        if entry and entry['container'] == 'grid':
            return int(owner.get('rows', 1)), int(owner.get('columns', 1))
        return None

    # ------------------------------------------------------------------------------------------------------------------
    def _free_cell(self, pointer: list, width: int, height: int, area: str = 'widgets') -> dict:
        """A free place of the given size in a page, grid or area, as the grid keys of an entry; smaller if need be."""
        rows, columns = self._grid_of(pointer, area)
        placements = [spec for spec in self._get(pointer).get(area) or []
                      if all(key in spec for key in GRID_KEYS)]
        width, height = min(width, columns), min(height, rows)
        while True:
            try:
                row, column = grid.find_space(rows, columns, placements, None, None, width, height)
                return {'row': row, 'column': column, 'width': width, 'height': height}
            except ValueError:
                if width == 1 and height == 1:
                    raise DesignError('There is no free cell left here') from None
                width, height = max(1, width // 2), max(1, height // 2)

    # === ACTIONS ======================================================================================================
    def _do_hello(self, message):
        return None

    # ------------------------------------------------------------------------------------------------------------------
    def _do_options(self, message):
        self.generate = bool(message.get('generate', self.generate))

    # ------------------------------------------------------------------------------------------------------------------
    def _do_move(self, message):
        spec = self._get(message['pointer'])
        for key in GRID_KEYS:
            if key in message:
                spec[key] = max(1, int(message[key]))

    # ------------------------------------------------------------------------------------------------------------------
    def _do_add_widget(self, message):
        pointer = list(message['pointer'])
        area = message.get('area') or 'widgets'
        if area not in AREAS + ('widgets',):
            raise DesignError(f"Unknown area '{area}'")
        owner = self._get(pointer)
        type_name = str(message['type'])
        entry = self.types.get(type_name)
        if entry is None:
            raise DesignError(f"Unknown widget type '{type_name}'")
        is_page = area == 'widgets' and len(pointer) >= 2 and pointer[-2] == 'pages'
        spec = {'id': self._new_id(type_name), 'type': type_name}
        size = self._grid_of(pointer, area)
        if size is not None:
            width, height = entry['size']
            if is_page:  # sizes are meant for the default page grid
                width, height = max(1, round(width * size[1] / 50)), max(1, round(height * size[0] / 18))
            else:
                width, height = 1, 1
            width, height = min(width, size[1]), min(height, size[0])
            if all(key in message for key in ('row', 'column')):  # dropped at a place
                spec.update(row=int(message['row']), column=int(message['column']),
                            width=int(message.get('width', width)), height=int(message.get('height', height)))
            else:
                spec.update(self._free_cell(pointer, width, height, area))
        elif (self.types.get(str(owner.get('type'))) or {}).get('container') != 'node':
            raise DesignError(f"A {owner.get('type')} cannot hold widgets")
        spec.update(copy.deepcopy(NEW.get(type_name, {})))
        owner.setdefault(area, []).append(spec)
        return {'select': pointer + [area, len(owner[area]) - 1]}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_set_area(self, message):
        """Give a bottom area its size in cells; for a category this is also what switches the area on."""
        pointer = list(message.get('pointer') or [])
        owner = self._get(pointer)
        try:
            size = [max(1, int(message['rows'])), max(1, int(message['columns']))]
        except (KeyError, TypeError, ValueError):
            raise DesignError('An area needs a number of rows and of columns') from None
        options = self.design.data.setdefault('gui', {}).setdefault('options', {})
        if not pointer:
            options['bottom_group_size'] = size
        else:
            owner['bottom_group_size'] = size
            options.setdefault('category_bottom_group_size', list(size))  # makes room for it in the bottom bar
        return {'select': pointer + ['bottom_group']}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_duplicate(self, message):
        pointer = list(message['pointer'])
        spec = self._get(pointer)
        siblings = self._get(pointer[:-1])
        clone = copy.deepcopy(spec)

        def rename(entry):
            taken = self._all_ids() | renamed
            base = re.sub(r'\d+$', '', str(entry['id'])) or 'widget'
            number = 2
            while f'{base}{number}' in taken:
                number += 1
            entry['id'] = f'{base}{number}'
            renamed.add(entry['id'])
            for child in entry.get('widgets') or []:
                rename(child)

        renamed: set = set()
        rename(clone)
        area = pointer[-2]
        if all(key in clone for key in GRID_KEYS) and self._grid_of(pointer[:-2], area) is not None:
            clone.update(self._free_cell(pointer[:-2], int(clone['width']), int(clone['height']), area))
        siblings.append(clone)
        return {'select': pointer[:-1] + [len(siblings) - 1]}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_delete(self, message):
        pointer = list(message['pointer'])
        siblings = self._get(pointer[:-1])
        if pointer[-2] == 'pages' and len(siblings) == 1:
            raise DesignError('A category needs at least one page')
        del siblings[pointer[-1]]
        return {'select': None}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_add_page(self, message):
        pointer = list(message['pointer'])
        category = self._get(pointer)
        pages = category.setdefault('pages', [])
        page_id = self._section_id(message.get('id'), 'page', [str(page.get('id')) for page in pages])
        pages.append({'id': page_id, 'name': message.get('name') or page_id.replace('_', ' ').capitalize(),
                      'widgets': []})
        return {'select': pointer + ['pages', len(pages) - 1]}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_add_category(self, message):
        pointer = list(message.get('pointer') or [])
        parent = self._get(pointer)
        categories = parent.setdefault('categories', [])
        category_id = self._section_id(message.get('id'), 'category',
                                       [str(category.get('id')) for category in categories])
        name = message.get('name') or category_id.replace('_', ' ').capitalize()
        categories.append({'id': category_id, 'name': name, 'icon': name[:1].upper(),
                           'pages': [{'id': 'page1', 'name': 'Page 1', 'widgets': []}]})
        return {'select': pointer + ['categories', len(categories) - 1, 'pages', 0]}

    # ------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _section_id(wanted, base: str, taken: list) -> str:
        if wanted:
            wanted = design_module._name(str(wanted).strip())
            if wanted in taken:
                raise DesignError(f"There is already a {base} with the id '{wanted}'")
            return wanted
        number = 1
        while f'{base}{number}' in taken:
            number += 1
        return f'{base}{number}'

    # ------------------------------------------------------------------------------------------------------------------
    def _do_set(self, message):
        """Set one field of a widget, page or category from the text the user typed; empty text removes it."""
        pointer = list(message['pointer'])
        spec = self._get(pointer)
        key = str(message['key'])
        text = message.get('value')
        text = '' if text is None else str(text)
        kind = pointer[-2] if len(pointer) >= 2 else ''
        is_widget = kind not in ('pages', 'categories')

        def parsed():
            try:
                return yaml.safe_load(text)
            except yaml.YAMLError:
                return text

        if key == 'id':
            new_id = text.strip()
            if not new_id or not check_id(new_id) or not re.fullmatch(r'[A-Za-z_]\w*', new_id):
                raise DesignError(f"'{new_id}' cannot be an id: use letters, digits and _, not starting with a digit")
            if any(other is not spec and str(other.get('id')) == new_id for other in self._get(pointer[:-1])):
                raise DesignError(f"There is already an entry with the id '{new_id}' here")
            spec['id'] = new_id
        elif key.startswith('place.'):
            place = dict(spec.get('place') or {})
            if text.strip() == '':
                place.pop(key[6:], None)
            else:
                place[key[6:]] = text if key == 'place.title' else parsed()
            spec['place'] = place
            if not place:
                del spec['place']
        elif text.strip() == '' and not message.get('keep_empty'):
            spec.pop(key, None)
        elif is_widget and key in GRID_KEYS:
            spec[key] = max(1, int(float(text)))
        elif is_widget and key == 'bind':
            spec[key] = text.strip()
        elif not is_widget:
            spec[key] = text if key in ('name', 'icon') else parsed()
        else:
            default = next((option['default'] for option in self.types.get(str(spec.get('type')), {}).get('options', [])
                            if option['name'] == key), None)
            spec[key] = text if isinstance(default, str) else parsed()

    # ------------------------------------------------------------------------------------------------------------------
    def _do_undo(self, message):
        if not self._undo:
            return None
        self._redo.append(copy.deepcopy(self.design.data))
        self.design.data = self._undo.pop()
        self._sync()
        self.dirty = True
        return {'select': None}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_redo(self, message):
        if not self._redo:
            return None
        self._undo.append(copy.deepcopy(self.design.data))
        self.design.data = self._redo.pop()
        self._sync()
        self.dirty = True
        return {'select': None}

    # ------------------------------------------------------------------------------------------------------------------
    def _do_save(self, message):
        self.design.write()
        self.dirty = False
        note = f'Saved {os.path.basename(self.design.path)}'
        if self.generate:
            result = design_module.generate(self.design.path)
            script = os.path.basename(result['script'])
            if result['created']:
                note += f", wrote {script} with {len(result['added'])} functions"
            elif result['added']:
                note += f", added to {script}: {', '.join(result['added'])}"
            else:
                note += f', {script} is up to date'
            if result['unused']:
                note += f". No widget for: {', '.join(result['unused'])}"
        return {'note': note}
