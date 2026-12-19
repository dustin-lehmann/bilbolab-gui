"""
GUIs from a layout file.

The layout (which widgets, where, with which options) lives in a YAML file; the Python script only loads it and adds
behaviour. Widgets are reached by their id, so moving or restyling them never touches the script.

    # robot.gui.yaml
    categories:
      - id: demo
        pages:
          - id: home
            widgets:
              - {id: start, type: Button, row: 1, column: 1, width: 6, height: 3, text: Start}
              - {id: gain, type: SliderWidget, row: 4, column: 1, width: 12, height: 2, bind: controller.gain}

    # robot.py
    from bilbolab_gui import design

    gui = design.load('robot.gui.yaml')
    ui = gui.ui

    def on_start_click():               # connected by its name: on_<widget id>_<callback>
        ui.gain.value = 5

    design.start(gui, globals())        # connects the on_... functions, resolves the bindings, starts the GUI

`generate()` writes such a script for a layout, with an empty function per widget, and a typed `<name>_ui.py` for
autocompletion. Run again after the layout changed, it only appends functions for new widgets.

    python -m bilbolab_gui.design new robot.gui.yaml         # a starter layout and its script
    python -m bilbolab_gui.design generate robot.gui.yaml    # the script for an existing layout
    python -m bilbolab_gui.design edit robot.gui.yaml        # the graphical editor (see designer.py)
"""
from __future__ import annotations

import ast
import difflib
import importlib
import inspect
import keyword
import os
import re
import sys
from typing import Any, Callable, Iterator

import yaml

from bilbolab_gui.utils.logging_utils import Logger

_logger = Logger('GUI design', 'INFO')

# Keys of a widget entry that are not options of the widget
RESERVED = ('id', 'type', 'row', 'column', 'width', 'height', 'place', 'bind', 'widgets', 'extra')
GRID_KEYS = ('row', 'column', 'width', 'height')

# The callback a skeleton gets a function for, per widget: the first of these the widget has
MAIN_EVENTS = ('value_changed', 'changed', 'selection_changed', 'position_changed', 'mode_clicked', 'applied',
               'toggled', 'click')

# Parameter names of the generated functions, {callback: parameters}; ('Class', callback) for exceptions
HANDLER_PARAMETERS = {
    'value_changed': 'value',
    'changed': 'value',
    'selection_changed': 'value',
    'position_changed': 'x, y',
    'mode_clicked': 'widget, mode_id',
    'applied': 'changes',
    'toggled': 'collapsed',
    ('Tabs', 'changed'): 'child, title',
}

START_MARKER = '# === START'


class DesignError(Exception):
    pass


# === WIDGET TYPES =====================================================================================================
_extra_types: dict[str, type] = {}


def register(cls: type, name: str | None = None) -> type:
    """Make a widget class of your own usable as `type: <name>` in layout files. Also works as a decorator."""
    _extra_types[name or cls.__name__] = cls
    return cls


def widget_types() -> dict[str, type]:
    """Every widget class a layout file can name, {name: class}."""
    from bilbolab_gui import widgets, layout
    from bilbolab_gui.widgets import Widget
    types = {}
    for module in (widgets, layout):
        for name, obj in vars(module).items():
            if inspect.isclass(obj) and issubclass(obj, Widget) and obj is not Widget:
                types[name] = obj
    types.update(_extra_types)
    return types


def _resolve_type(name: str, where: str) -> type:
    types = widget_types()
    if name in types:
        return types[name]
    if '.' in name:  # a class anywhere: package.module.Class
        module_name, _, class_name = name.rpartition('.')
        try:
            return getattr(importlib.import_module(module_name), class_name)
        except (ImportError, AttributeError) as e:
            raise DesignError(f"{where}: cannot import the widget type '{name}' ({e})") from None
    close = difflib.get_close_matches(name, types, n=1)
    raise DesignError(f"{where}: unknown widget type '{name}'" + (f", did you mean '{close[0]}'?" if close else ''))


def _convert_options(cls: type, options: dict) -> dict:
    """Options that a widget wants as objects, built from the plain values a YAML file can hold."""
    if cls.__name__ == 'StatusWidget':
        from bilbolab_gui.widgets import StatusWidgetElement
        options['elements'] = {key: element if isinstance(element, StatusWidgetElement)
                               else StatusWidgetElement(**element)
                               for key, element in (options.get('elements') or {}).items()}
    return options


def _make_widget(spec: dict, where: str):
    """One widget from its entry, without its children."""
    if not isinstance(spec, dict) or 'id' not in spec or 'type' not in spec:
        raise DesignError(f"{where}: a widget needs an 'id' and a 'type', got {spec!r}")
    where = f"{where}/{spec['id']}"
    cls = _resolve_type(str(spec['type']), where)
    options = {key: value for key, value in spec.items() if key not in RESERVED}
    options.update(spec.get('extra') or {})  # options whose name is one of the reserved keys
    try:
        return cls(str(spec['id']), **_convert_options(cls, options))
    except (TypeError, ValueError) as e:
        raise DesignError(f"{where} ({cls.__name__}): {e}") from None


# === BUILDING =========================================================================================================
def place(gui, parent, entries, where: str):
    """Build the widgets of a list of entries and put them into a page, a grid or a layout node."""
    for spec in entries or []:
        widget = _make_widget(spec, where)
        here = f"{where}/{widget.id}"
        try:
            if hasattr(parent, 'addWidget'):  # a page, a grid or a group: placed by cell
                parent.addWidget(widget, **{key: spec[key] for key in GRID_KEYS if key in spec})
            else:  # a layout node with placement options of its own
                parent.add(widget, **(spec.get('place') or {}))
        except (TypeError, ValueError) as e:
            raise DesignError(f"{here}: {e}") from None
        if spec.get('bind'):
            gui._pending_bindings.append((widget, spec['bind'], here))
        if spec.get('widgets'):
            if not (hasattr(widget, 'addWidget') or hasattr(widget, 'add')):
                raise DesignError(f"{here}: a {type(widget).__name__} cannot hold widgets")
            place(gui, widget, spec['widgets'], here)


def add_categories(gui, parent, entries, where: str = ''):
    """Build the categories of a layout, with their pages and widgets, below a GUI or a category."""
    from bilbolab_gui.gui import Category, Page
    for spec in entries or []:
        if not isinstance(spec, dict) or 'id' not in spec:
            raise DesignError(f"{where or 'categories'}: a category needs an 'id'")
        here = f"{where}/{spec['id']}".lstrip('/')
        options = {key: value for key, value in spec.items()
                   if key not in ('id', 'pages', 'categories', 'headbar', 'bottom_group')}
        if spec.get('bottom_group') and 'bottom_group_size' not in options:
            raise DesignError(f"{here}: give 'bottom_group_size: [rows, columns]' to use 'bottom_group'")
        try:
            category = Category(id=str(spec['id']), **options)
            parent.addCategory(category)
        except (TypeError, ValueError) as e:
            raise DesignError(f"{here}: {e}") from None
        place(gui, category.headbar, spec.get('headbar'), f"{here}/headbar")
        place(gui, category.bottom_group, spec.get('bottom_group'), f"{here}/bottom")
        for page_spec in spec.get('pages') or []:
            if not isinstance(page_spec, dict) or 'id' not in page_spec:
                raise DesignError(f"{here}: a page needs an 'id'")
            options = {key: value for key, value in page_spec.items() if key not in ('id', 'widgets')}
            try:
                page = Page(id=str(page_spec['id']), **options)
                category.addPage(page)
            except (TypeError, ValueError) as e:
                raise DesignError(f"{here}/{page_spec['id']}: {e}") from None
            place(gui, page, page_spec.get('widgets'), f"{here}/{page.id}")
        add_categories(gui, category, spec.get('categories'), here)


def populate(gui, data: dict):
    """Put everything a layout describes into a GUI."""
    if not hasattr(gui, '_pending_bindings'):
        gui._pending_bindings = []
    add_categories(gui, gui, data.get('categories'))
    place(gui, gui.bottom_group, data.get('bottom_group'), 'bottom')


# === DESIGN ===========================================================================================================
class Design:
    """
    A layout file in memory. `build()` makes the GUI; `write()` saves the layout again.
    The data is the plain structure of the file (dicts and lists), so tools can change it and write it back.
    """

    def __init__(self, data: dict | None = None, path: str | None = None):
        self.data = data if data is not None else {}
        self.path = path

    # === METHODS ======================================================================================================
    @classmethod
    def read(cls, path: str) -> Design:
        with open(path, encoding='utf-8') as file:
            data = yaml.safe_load(file) or {}
        if not isinstance(data, dict):
            raise DesignError(f"{path}: the layout must be a mapping with 'categories'")
        return cls(data, os.path.abspath(path))

    # ------------------------------------------------------------------------------------------------------------------
    def write(self, path: str | None = None):
        path = path or self.path
        if path is None:
            raise DesignError('No path to write the layout to')
        with open(path, 'w', encoding='utf-8') as file:
            yaml.safe_dump(self.data, file, sort_keys=False, allow_unicode=True, width=120, default_flow_style=None)
        self.path = os.path.abspath(path)

    # ------------------------------------------------------------------------------------------------------------------
    def widgets(self) -> Iterator[tuple[tuple[str, ...], dict]]:
        """Every widget entry of the layout with its path, e.g. (('demo', 'home', 'start'), {...})."""

        def below(path, entries):
            for spec in entries or []:
                yield path + (str(spec.get('id')),), spec
                yield from below(path + (str(spec.get('id')),), spec.get('widgets'))

        def categories(path, entries):
            for category in entries or []:
                here = path + (str(category.get('id')),)
                yield from below(here + ('headbar',), category.get('headbar'))
                yield from below(here + ('bottom',), category.get('bottom_group'))
                for page in category.get('pages') or []:
                    yield from below(here + (str(page.get('id')),), page.get('widgets'))
                yield from categories(here, category.get('categories'))

        yield from below(('bottom',), self.data.get('bottom_group'))
        yield from categories((), self.data.get('categories'))

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, context: Any = None, **gui_arguments):
        """
        Make the GUI this layout describes.

        :param context: where the `bind:` entries find their targets: a dict or an object. Without it they are
                        resolved by `connect()` / `start()`.
        :param gui_arguments: arguments of `GUI(...)`; they replace what the file says under `gui:`
        """
        from bilbolab_gui.gui import GUI
        from bilbolab_gui.utils.network.network import getHostIP

        settings = {'run_js': True, **(self.data.get('gui') or {}), **gui_arguments}
        if 'id' not in settings:
            name = os.path.basename(self.path or 'gui').split('.')[0]
            settings['id'] = re.sub(r'\W', '_', name) or 'gui'
        if not settings.get('host'):
            settings['host'] = getHostIP() or 'localhost'  # no network: this computer only
        gui = GUI(**settings)
        gui.design = self
        gui._pending_bindings = []

        populate(gui, self.data)

        if context is not None:
            _resolve_bindings(gui, context)
        return gui


# === LOADING ==========================================================================================================
def load(path: str, context: Any = None, **gui_arguments):
    """
    Build the GUI a layout file describes: `gui = design.load('robot.gui.yaml')`.

    :param context: where `bind:` entries find their targets (a dict such as `globals()`, or an object)
    :param gui_arguments: arguments of `GUI(...)`, e.g. host='localhost', run_js=False
    """
    return Design.read(path).build(context=context, **gui_arguments)


# === ACCESS BY ID =====================================================================================================
def _walk(node) -> Iterator[tuple[tuple[str, ...], Any]]:
    """Every widget below a GUI, category, page or widget, with its path relative to that node."""
    from bilbolab_gui.gui import GUI, Category, Page

    def below(path, children):
        for child in list((children or {}).values()):
            yield path + (child.id,), child
            yield from below(path + (child.id,), child.getChildren())

    if isinstance(node, Page):
        yield from below((), node.objects)
    elif isinstance(node, Category):
        yield from below(('headbar',), node.headbar.objects)
        if node.bottom_group is not None:
            yield from below(('bottom',), node.bottom_group.objects)
        for page in list(node.pages.values()):
            for path, widget in _walk(page):
                yield (page.id,) + path, widget
        for category in list(node.categories.values()):
            for path, widget in _walk(category):
                yield (category.id,) + path, widget
    elif isinstance(node, GUI):
        yield from below(('bottom',), node.bottom_group.objects)
        for category in list(node.categories.values()):
            for path, widget in _walk(category):
                yield (category.id,) + path, widget
    else:
        yield from below((), node.getChildren())


class UI:
    """
    The widgets of a GUI by their ids: `gui.ui.start`, or with the way there: `gui.ui.demo.home.start`.

    A short name works as long as only one widget below has that id. `ui['demo/home/start']` takes a path, also
    for ids that are not Python names. Calling a category or page (`ui.demo.home()`) gives the object itself.
    """

    def __init__(self, node):
        object.__setattr__(self, '_node', node)

    def __call__(self):
        return self._node

    def _sections(self) -> dict:
        """Categories and pages directly below this one."""
        node = self._node
        return {**getattr(node, 'categories', {}), **getattr(node, 'pages', {})}

    def __getattr__(self, name: str):
        if name.startswith('__'):
            raise AttributeError(name)
        sections = self._sections()
        if name in sections:
            return UI(sections[name])
        matches = [(path, widget) for path, widget in _walk(self._node) if path[-1] == name]
        if len(matches) == 1:
            return matches[0][1]
        if not matches:
            known = sorted({path[-1] for path, _ in _walk(self._node)} | set(sections))
            close = difflib.get_close_matches(name, known, n=1)
            raise AttributeError(f"No widget, page or category with the id '{name}'"
                                 + (f", did you mean '{close[0]}'?" if close else ''))
        direct = [match for match in matches if len(match[0]) == 1]
        if len(direct) == 1:
            return direct[0][1]
        raise AttributeError(f"'{name}' is the id of several widgets: {', '.join('/'.join(p) for p, _ in matches)}. "
                             f"Say which one, e.g. ui['{'/'.join(matches[0][0])}']")

    def __getitem__(self, path: str):
        parts = tuple(part for part in path.split('/') if part)
        for widget_path, widget in _walk(self._node):
            if widget_path == parts:
                return widget
        node = self
        try:
            for part in parts:
                node = getattr(node, part)
        except AttributeError:
            raise KeyError(path) from None
        return node

    def __setattr__(self, name, value):
        raise AttributeError(f"ui.{name} cannot be assigned. To set what a widget shows: ui.{name}.value = ...")

    def __dir__(self):
        return sorted(set(self._sections()) | {path[-1] for path, _ in _walk(self._node)})

    def __repr__(self):
        return f"<UI of {type(self._node).__name__} '{self._node.id}': {', '.join(dir(self))}>"


# === HANDLERS =========================================================================================================
def _name(text: str) -> str:
    return re.sub(r'\W', '_', text)


def callback_names(widget) -> list[str]:
    callbacks = getattr(widget, 'callbacks', None)
    return sorted(name for name in dir(callbacks)
                  if not name.startswith('_') and hasattr(getattr(callbacks, name, None), 'register'))


def _handler_names(widgets: list[tuple[tuple[str, ...], Any]]) -> dict[str, list[tuple[tuple[str, ...], Any, str]]]:
    """
    Every function name that can stand for a callback, {name: [(path, widget, callback), ...]}.
    A widget is named by the end of its path: on_start_click, on_home_start_click, on_demo_home_start_click.
    """
    names = {}
    for path, widget in widgets:
        for callback in callback_names(widget):
            for length in range(1, len(path) + 1):
                name = f"on_{_name('_'.join(path[-length:]))}_{callback}"
                entries = names.setdefault(name, [])
                if not any(entry[1] is widget and entry[2] == callback for entry in entries):
                    entries.append((path, widget, callback))
    return names


def _adapt(function: Callable) -> Callable:
    """Call a handler with as many of the callback's arguments as it takes, so `def on_start_click():` works."""
    try:
        parameters = inspect.signature(function).parameters.values()
    except (TypeError, ValueError):
        return function
    kinds = [parameter.kind for parameter in parameters]
    if inspect.Parameter.VAR_POSITIONAL in kinds:
        count = None
    else:
        count = sum(kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
                    for kind in kinds)
    takes_all = inspect.Parameter.VAR_KEYWORD in kinds
    positional = [parameter.name for parameter in parameters
                  if parameter.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)]
    named = {parameter.name for parameter in parameters
             if parameter.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)}

    def handler(*args, **kwargs):
        if count is not None:
            args = args[:count]
        if not takes_all:
            filled = set(positional[:len(args)])  # already given by position
            kwargs = {key: value for key, value in kwargs.items() if key in named and key not in filled}
        return function(*args, **kwargs)

    handler.__name__ = getattr(function, '__name__', 'handler')
    handler.__wrapped__ = function
    return handler


def _lookup(source: Any, name: str):
    if isinstance(source, dict):
        return source[name]
    try:
        return getattr(source, name)
    except AttributeError:
        raise KeyError(name) from None


def _resolve_bindings(gui, context: Any):
    """Turn the `bind:` entries of the layout into bindings, with their targets looked up in the context."""
    pending, gui._pending_bindings = getattr(gui, '_pending_bindings', []), []
    for widget, entry, where in pending:
        options = dict(entry) if isinstance(entry, dict) else {'target': entry}
        expression = str(options.pop('target', ''))
        parts = expression.split('.')
        try:
            target = _lookup(context, parts[0])
            for part in parts[1:-1]:
                target = _lookup(target, part)
        except KeyError as e:
            raise DesignError(f"{where}: bind '{expression}': there is no {e} in your program. Create it before "
                              f"the GUI is started, or remove the binding from the layout.") from None
        try:
            if len(parts) == 1:
                widget.bind(target, **options)
            else:
                widget.bind(target, parts[-1], **options)
        except (TypeError, ValueError) as e:
            raise DesignError(f"{where}: bind '{expression}': {e}") from None


def connect(gui, handlers: Any, context: Any = None) -> list[str]:
    """
    Connect functions to the callbacks they are named after, and resolve the bindings of the layout.

        def on_start_click(): ...            # the click of the widget 'start'
        def on_speed_value_changed(value): ...
        def on_home_start_click(): ...       # with the page in front, when two widgets are called 'start'

        design.connect(gui, globals())

    A function takes as many of the callback's arguments as it wants: none, `value`, or `*args, **kwargs`.

    :param handlers: where the functions are: a dict such as `globals()`, a module or an object
    :param context: where the `bind:` entries find their targets; by default the same as `handlers`
    :return: the names of the functions that were connected
    """
    if isinstance(handlers, dict):
        candidates = dict(handlers)
    else:
        candidates = {name: getattr(handlers, name, None) for name in dir(handlers) if name.startswith('on_')}
    candidates = {name: function for name, function in candidates.items()
                  if name.startswith('on_') and callable(function)}

    names = _handler_names(list(_walk(gui)))
    connected = getattr(gui, '_connected_handlers', None)
    if connected is None:
        connected = gui._connected_handlers = set()

    done = []
    for name, function in candidates.items():
        matches = names.get(name)
        if not matches:
            close = difflib.get_close_matches(name, names, n=1)
            _logger.warning(f"{name}() matches no widget and callback"
                            + (f", did you mean {close[0]}?" if close else ''))
            continue
        if len(matches) > 1:
            choices = ', '.join(f"on_{_name('_'.join(path[-2:]))}_{callback}" for path, _, callback in matches)
            raise DesignError(f"{name}() could be for several widgets ({', '.join('/'.join(m[0]) for m in matches)}). "
                              f"Name it after the one you mean: {choices}")
        path, widget, callback = matches[0]
        if (id(widget), callback, function) in connected:
            continue
        connected.add((id(widget), callback, function))
        getattr(widget.callbacks, callback).register(_adapt(function))
        done.append(name)

    _resolve_bindings(gui, context if context is not None else handlers)
    return done


def start(gui, handlers: Any = None, context: Any = None):
    """`connect()` and then `gui.start()`. It returns at once; keep the program alive with your own loop."""
    if handlers is not None:
        connect(gui, handlers, context)
    gui.start()


# === CODE GENERATION ==================================================================================================
def _module_of(cls: type) -> str:
    from bilbolab_gui import widgets, layout
    for module in (layout, widgets):
        if getattr(module, cls.__name__, None) is cls:
            return module.__name__
    return cls.__module__


def _is_name(text: str) -> bool:
    return text.isidentifier() and not keyword.iskeyword(text)


def _ui_module(design: Design, layout_file: str) -> str:
    """The source of <name>_ui.py: loads the layout and tells the editor which widget has which class."""
    widgets = [(path, _resolve_type(str(spec.get('type')), '/'.join(path))) for path, spec in design.widgets()]
    imports: dict[str, set] = {}
    for _, cls in widgets:
        imports.setdefault(_module_of(cls), set()).add(cls.__name__)

    classes = []

    def namespace(class_name: str, prefix: tuple, sections: list[tuple[str, str]]):
        below = [(path[len(prefix):], cls) for path, cls in widgets if path[:len(prefix)] == prefix]
        lines = [f'    {name}: {section_class}' for name, section_class in sections if _is_name(name)]
        taken = {name for name, _ in sections}
        for name in dict.fromkeys(path[-1] for path, _ in below):
            matches = [(path, cls) for path, cls in below if path[-1] == name]
            direct = [match for match in matches if len(match[0]) == 1]
            match = matches[0] if len(matches) == 1 else direct[0] if len(direct) == 1 else None
            if match is not None and name not in taken and _is_name(name):
                lines.append(f'    {name}: {match[1].__name__}')
        classes.append(f'class {class_name}:\n' + '\n'.join(lines or ['    pass']))

    def categories(entries, prefix: tuple) -> list[tuple[str, str]]:
        sections = []
        for category in entries or []:
            here = prefix + (str(category.get('id')),)
            class_name = '_' + ''.join(_name(part).title().replace('_', '') for part in here)
            inner = categories(category.get('categories'), here)
            for page in category.get('pages') or []:
                page_class = f"{class_name}{_name(str(page.get('id'))).title().replace('_', '')}"
                namespace(page_class, here + (str(page.get('id')),), [])
                inner.append((str(page.get('id')), page_class))
            namespace(class_name, here, inner)
            sections.append((str(category.get('id')), class_name))
        return sections

    namespace('UI', (), categories(design.data.get('categories'), ()))

    lines = [f'"""Generated from {layout_file} by bilbolab_gui.design. Do not edit: it is written again whenever the',
             'layout changes. It loads the GUI and tells your editor which widgets there are."""',
             'import os', '',
             'from bilbolab_gui import design']
    lines += [f"from {module} import {', '.join(sorted(names))}" for module, names in sorted(imports.items())]
    lines += ['', '', '\n\n\n'.join(classes), '', '',
              f"gui = design.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), {layout_file!r}))",
              'ui: UI = gui.ui  # the widgets by their ids: ui.<id>', '', '',
              'def start(handlers):',
              '    """Connect the on_... functions and the bindings of the layout, then start the GUI."""',
              '    design.start(gui, handlers)', '']
    return '\n'.join(lines)


def _stubs(design: Design, events: str = 'main') -> list[tuple[str, str]]:
    """The functions a script for this layout can have: [(name, source), ...], one per widget and event."""
    widgets = [(path, _make_widget(spec, '/'.join(path[:-1]))) for path, spec in design.widgets()]
    names = _handler_names(widgets)
    stubs = []
    for path, widget in widgets:
        callbacks = [name for name in callback_names(widget) if name != 'first_built']
        if events != 'all':
            callbacks = [name for name in MAIN_EVENTS if name in callbacks][:1]
        for callback in callbacks:
            name = next((candidate for length in range(1, len(path) + 1)
                         if len(names[candidate := f"on_{_name('_'.join(path[-length:]))}_{callback}"]) == 1),
                        f"on_{_name('_'.join(path))}_{callback}")
            parameters = HANDLER_PARAMETERS.get((type(widget).__name__, callback),
                                                HANDLER_PARAMETERS.get(callback, ''))
            stubs.append((name, f"def {name}({parameters}):\n"
                                f"    # {type(widget).__name__} '{path[-1]}' ({'/'.join(path[:-1])}): {callback}\n"
                                f"    pass\n"))
    return stubs


def _script(layout_file: str, ui_module: str, stubs: list[tuple[str, str]]) -> str:
    functions = '\n\n'.join(source for _, source in stubs)
    return f'''"""
The program behind {layout_file}. This file is yours: fill in the functions below.

A function named on_<widget id>_<callback> is called when that happens in the GUI. The widgets are in `ui`,
e.g. `ui.<id>.value = 3`. When the layout changes, generate again: functions for new widgets are added,
nothing you wrote is changed.
"""
import time

from {ui_module} import gui, ui, start


# === HANDLERS =========================================================================================================
{functions}

{START_MARKER} (keep this at the end of the file) {'=' * 68}
if __name__ == '__main__':
    start(globals())
    while True:
        time.sleep(0.1)
'''


def generate(layout: str, script: str | None = None, events: str = 'main') -> dict:
    """
    Write the Python side of a layout file, next to it:

      <name>_ui.py   loads the layout and lists the widgets with their classes. Written again every time.
      <name>.py      the program, with an empty function per widget. Written once; later runs only add the
                     functions that are missing and never change the rest.

    :param layout: the layout file, e.g. 'robot.gui.yaml'
    :param script: path of the program, if it should not be '<name>.py' next to the layout
    :param events: 'main' for one function per widget (a button's click, a slider's value_changed), 'all' for
                   every callback
    :return: {'ui': path, 'script': path, 'created': bool, 'added': [function names], 'unused': [function names]}
    """
    design = Design.read(layout)
    folder = os.path.dirname(design.path)
    layout_file = os.path.basename(design.path)
    stem = _name(layout_file.split('.')[0]) or 'gui'
    if script is None:
        script = os.path.join(folder, f'{stem}.py')
    ui_module = f'{stem}_ui'
    ui_path = os.path.join(os.path.dirname(os.path.abspath(script)), f'{ui_module}.py')
    relative = os.path.relpath(design.path, os.path.dirname(ui_path))

    with open(ui_path, 'w', encoding='utf-8') as file:
        file.write(_ui_module(design, relative))

    stubs = _stubs(design, events)
    result = {'ui': ui_path, 'script': os.path.abspath(script), 'created': False, 'added': [], 'unused': []}

    if not os.path.exists(script):
        with open(script, 'w', encoding='utf-8') as file:
            file.write(_script(layout_file, ui_module, stubs))
        result['created'] = True
        result['added'] = [name for name, _ in stubs]
        return result

    with open(script, encoding='utf-8') as file:
        source = file.read()
    try:
        existing = {node.name for node in ast.walk(ast.parse(source))
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    except SyntaxError as e:
        raise DesignError(f"{script} has a syntax error (line {e.lineno}), so no functions were added") from None

    widgets = [(path, _make_widget(spec, '/'.join(path[:-1]))) for path, spec in design.widgets()]
    known = _handler_names(widgets)
    result['unused'] = sorted(name for name in existing if name.startswith('on_') and name not in known)
    # a function that already serves the same widget and callback under another of its names counts as present
    served = {(entry[0], entry[2]) for name in existing for entry in known.get(name, []) if len(known[name]) == 1}
    missing = [(name, text) for name, text in stubs
               if name not in existing and not ({(e[0], e[2]) for e in known[name]} & served)]
    if missing:
        block = '\n\n'.join(text for _, text in missing) + '\n\n'
        lines = source.splitlines(keepends=True)
        index = next((i for i, line in enumerate(lines) if line.startswith(START_MARKER)), None)
        if index is None:
            index = next((i for i, line in enumerate(lines) if re.match(r'if\s+__name__\s*==', line)), len(lines))
        if index > 0 and not lines[index - 1].endswith('\n'):
            lines[index - 1] += '\n'
        lines.insert(index, ('\n' if index > 0 and lines[index - 1].strip() else '') + block)
        with open(script, 'w', encoding='utf-8') as file:
            file.write(''.join(lines))
        result['added'] = [name for name, _ in missing]
    return result


STARTER = '''# A layout for bilbolab-gui. Widgets: id, type, the cells they cover, then their options.
gui:
  id: {id}

categories:
  - id: main
    name: Main
    icon: M
    pages:
      - id: home
        name: Home
        widgets:
          - {{id: title, type: TextWidget, row: 1, column: 1, width: 12, height: 2, text: Hello, font_size: 16}}
          - {{id: start, type: Button, row: 3, column: 1, width: 6, height: 3, text: Start, color: [0.15, 0.45, 0.2]}}
          - {{id: speed, type: SliderWidget, row: 6, column: 1, width: 12, height: 3, title: Speed,
             min_value: 0, max_value: 100, value: 40}}
'''


# === COMMAND LINE =====================================================================================================
def main(arguments: list[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(prog='python -m bilbolab_gui.design', description='GUIs from a layout file')
    commands = parser.add_subparsers(dest='command', required=True)
    for name, text in (('new', 'write a starter layout and its program'),
                       ('generate', 'write or update the program for a layout')):
        command = commands.add_parser(name, help=text)
        command.add_argument('layout', help='the layout file, e.g. robot.gui.yaml')
        command.add_argument('--script', help='path of the program (default: <name>.py next to the layout)')
        command.add_argument('--all-events', action='store_true', help='a function for every callback')
    command = commands.add_parser('edit', help='open the layout in the graphical editor')
    command.add_argument('layout', help='the layout file; it is created if it does not exist')
    command.add_argument('--host', help='address to serve on (default: the address of this computer)')
    options = parser.parse_args(arguments)

    if options.command == 'edit':
        from bilbolab_gui.designer import Editor
        try:
            Editor(options.layout, **({'host': options.host} if options.host else {})).run()
        except (DesignError, OSError, yaml.YAMLError) as e:
            print(f'Error: {e}')
            return 1
        return 0

    try:
        if options.command == 'new':
            if os.path.exists(options.layout):
                print(f'{options.layout} already exists')
                return 1
            with open(options.layout, 'w', encoding='utf-8') as file:
                file.write(STARTER.format(id=_name(os.path.basename(options.layout).split('.')[0]) or 'gui'))
            print(f'Wrote {options.layout}')
        result = generate(options.layout, options.script, 'all' if options.all_events else 'main')
    except (DesignError, OSError, yaml.YAMLError) as e:
        print(f'Error: {e}')
        return 1

    print(f"Wrote {os.path.relpath(result['ui'])}")
    if result['created']:
        print(f"Wrote {os.path.relpath(result['script'])} with {len(result['added'])} functions to fill in")
    elif result['added']:
        print(f"Added to {os.path.relpath(result['script'])}: {', '.join(result['added'])}")
    else:
        print(f"{os.path.relpath(result['script'])} is up to date")
    if result['unused']:
        print(f"No longer matching a widget: {', '.join(result['unused'])}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
