"""
Write the widget reference: docs/widgets/<Widget>.md for every widget and docs/Widget-Reference.md as the index.

What comes from where:
  options, Python defaults, callbacks   the widget classes themselves (built from tools/widget_catalog.py)
  browser defaults                      tools/frontend_defaults.json (tools/dump_frontend_defaults.py)
  what each option and callback means   tools/widget_descriptions.json (written from reading the code; edit it there)
  examples                              tools/widget_examples.py
  animations                            docs/images/widgets/<Widget>.gif (tools/record_widgets.py)

Run from the root of the repository:
    python tools/widget_docs.py
"""
from __future__ import annotations

import dataclasses
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from widget_catalog import entries, CATEGORIES  # noqa: E402
from widget_examples import EXAMPLES  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'widgets')
GIFS = os.path.join(ROOT, 'docs', 'images', 'widgets')
NO_EFFECT = 'no effect found in the code'
INTERNAL = {'id', 'type', 'config', 'data'}

MODULES = {  # where a widget is imported from, as the docs show it
    'Grid': 'bilbolab_gui.layout', 'Stack': 'bilbolab_gui.layout', 'Tabs': 'bilbolab_gui.layout',
    'Collapsible': 'bilbolab_gui.layout', 'RT_Plot_Widget': 'bilbolab_gui.plots', 'LinePlotWidget': 'bilbolab_gui.plots',
    'MapWidget': 'bilbolab_gui.map', 'BabylonWidget': 'bilbolab_gui.scene3d',
}


def fmt(value) -> str:
    if value is None:
        return '—'
    if isinstance(value, float):
        value = round(value, 4)
    text = json.dumps(value) if not isinstance(value, str) else repr(value)
    if text in ('true', 'false'):
        text = text.capitalize()
    text = text.replace('null', 'None')
    if len(text) > 40:
        text = text[:37] + '…'
    return f'`{text}`'


def cell(text: str) -> str:
    return (text or '').replace('|', '\\|').replace('\n', ' ')


def python_defaults(widget) -> dict:
    config = getattr(widget, 'config', None)
    if dataclasses.is_dataclass(config):
        out = {}
        for field in dataclasses.fields(config):
            if field.default is not dataclasses.MISSING:
                out[field.name] = field.default
            elif field.default_factory is not dataclasses.MISSING:
                out[field.name] = field.default_factory()
            else:
                out[field.name] = None
        return out
    if isinstance(config, dict):
        return dict(config)
    return {}


def callback_names(widget) -> list[str]:
    callbacks = getattr(widget, 'callbacks', None)
    if callbacks is None:
        return []
    return sorted(name for name in dir(callbacks)
                  if not name.startswith('_') and hasattr(getattr(callbacks, name, None), 'register'))


def build(name: str, category: str, make, describe: dict, frontend: dict, common: set) -> tuple[str, dict]:
    if name == 'ImageWidget':  # needs a file to construct; read the config class instead
        from bilbolab_gui.lib.objects.python.image import ImageWidget, ImageWidgetConfig
        widget, cls = None, ImageWidget
        py = {f.name: (f.default if f.default is not dataclasses.MISSING else
                       f.default_factory() if f.default_factory is not dataclasses.MISSING else None)
              for f in dataclasses.fields(ImageWidgetConfig)}
        callbacks, widget_type = [], 'image'
    else:
        widget = make()
        cls = type(widget)
        py = python_defaults(widget)
        callbacks = callback_names(widget)
        widget_type = getattr(widget, 'type', None)
    fe = frontend.get(widget_type, {}).get('config', {}) if widget_type else {}
    info = describe.get(name, {})
    texts = info.get('options', {})

    lines = [f'# {name}', '']
    gif = os.path.join(GIFS, f'{name}.gif')
    if os.path.exists(gif):
        lines += [f'![{name}](../images/widgets/{name}.gif)', '']
    if info.get('summary'):
        lines += [info['summary'], '']
    lines += [f'Category: [{category}](../Widget-Reference.md#{category.lower().replace(" ", "-")})  ',
              f'Import: `from {MODULES.get(name, "bilbolab_gui.widgets")} import {name}`', '']

    if name in EXAMPLES:
        lines += ['## Example', '', '```python', EXAMPLES[name], '```', '']

    if info.get('constructor'):
        lines += ['## Arguments', '', '| Argument | Meaning |', '|---|---|']
        for arg, text in info['constructor'].items():
            lines.append(f'| `{cell(arg)}` | {cell(text)} |')
        lines.append('')

    # other spellings of an option (config._aliases) are mentioned in the notes, not listed as options of their own
    aliases = set(getattr(type(getattr(widget, 'config', None)), '_aliases', {}) or {})
    names = sorted((set(py) | set(fe) | set(texts)) - common - INTERNAL - aliases)
    names = [n for n in names if not n.startswith('_')]
    used, unused = [], []
    for option in names:
        text = texts.get(option, '')
        default = py.get(option)
        source = ''
        if default is None and option in fe and fe[option] is not None:
            default, source = fe[option], ' (browser)'
        row = f'| `{option}` | {fmt(default)}{source} | {cell(text) or "_Not described yet._"} |'
        (unused if NO_EFFECT in text.lower() else used).append(row)
    if used:
        lines += ['## Options', '',
                  'Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. '
                  'Options every widget has are on [Common options](Common-Options.md).', '',
                  '| Option | Default | Meaning |', '|---|---|---|'] + used + ['']
    if unused:
        lines += ['<details><summary>Accepted, but without an effect in the current code</summary>', '',
                  '| Option | Default | Note |', '|---|---|---|'] + unused + ['', '</details>', '']

    cb_texts = {**describe.get('_common', {}).get('callbacks', {}), **info.get('callbacks', {})}
    cb_all = sorted(set(callbacks) | set(cb_texts))
    if cb_all:
        lines += ['## Callbacks and events', '',
                  'Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with '
                  '`widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).',
                  '', '| Name | When | Arguments |', '|---|---|---|']
        for cb in cb_all:
            t = cb_texts.get(cb, {})
            when = t.get('when', '') if isinstance(t, dict) else str(t)
            args = t.get('arguments', '') if isinstance(t, dict) else ''
            lines.append(f'| `{cb}` | {cell(when) or "—"} | {cell(args) or "—"} |')
        lines.append('')

    if info.get('methods'):
        lines += ['## Methods and properties', '', '| | |', '|---|---|']
        for sig, text in info['methods'].items():
            lines.append(f'| `{cell(sig)}` | {cell(text)} |')
        lines.append('')

    notes = [n for n in info.get('notes', []) if n]
    if notes:
        lines += ['## Good to know', ''] + [f'- {n}' for n in notes] + ['']

    py_file = os.path.relpath(os.path.abspath(sys.modules[cls.__module__].__file__), ROOT)
    lines += ['---', f'Source: `{py_file}`. This page is generated by `tools/widget_docs.py`; '
                     'edit the descriptions in `tools/widget_descriptions.json`.', '']
    return '\n'.join(lines), {'name': name, 'category': category, 'summary': info.get('summary', ''),
                               'gif': os.path.exists(gif), 'undescribed': sum('_Not described yet._' in r for r in used)}


def common_page(describe: dict) -> str:
    from bilbolab_gui.lib.objects.config import WidgetConfig
    info = describe.get('_common', {})
    texts = info.get('options', {})
    lines = ['# Common options', '', 'Every widget accepts these. While one is left at its default, the widget\'s '
             'own default in the browser applies.', '', '| Option | Meaning |', '|---|---|']
    for key, text in texts.items():
        lines.append(f'| `{cell(key)}` | {cell(text)} |')
    documented = ' '.join(texts)
    missing = [f.name for f in dataclasses.fields(WidgetConfig) if f.name not in documented]
    for name in missing:
        lines.append(f'| `{name}` | _Not described yet._ |')
    if info.get('methods'):
        lines += ['', '## Methods every widget has', '', '| | |', '|---|---|']
        for sig, text in info['methods'].items():
            lines.append(f'| `{cell(sig)}` | {cell(text)} |')
    lines += ['', '---', 'Generated by `tools/widget_docs.py`.', '']
    return '\n'.join(lines)


def main():
    from bilbolab_gui.lib.objects.config import WidgetConfig
    common = {f.name for f in dataclasses.fields(WidgetConfig)}
    describe = json.load(open(os.path.join(HERE, 'widget_descriptions.json')))
    # the layout editor shows these texts next to the options: a small copy that ships with the package
    slim = {name: {key: info[key] for key in ('summary', 'constructor', 'options') if key in info}
            for name, info in describe.items()}
    with open(os.path.join(HERE, '..', 'bilbolab_gui', 'widget_descriptions.json'), 'w') as file:
        json.dump(slim, file, separators=(',', ':'), sort_keys=True)
    frontend = json.load(open(os.path.join(HERE, 'frontend_defaults.json')))
    os.makedirs(OUT, exist_ok=True)

    index = []
    for name, category, make in entries():
        text, meta = build(name, category, make, describe, frontend, common)
        open(os.path.join(OUT, f'{name}.md'), 'w').write(text)
        index.append(meta)
    open(os.path.join(OUT, 'Common-Options.md'), 'w').write(common_page(describe))

    lines = ['# Widget reference', '',
             'Every widget with its options and defaults, callbacks and events, methods, an example and an '
             'animation. The pages are generated from the code, so they list every option a widget really has; '
             'options that are accepted but do nothing are listed separately on each page.', '',
             'Options all widgets share: [Common options](widgets/Common-Options.md).', '']
    for category in CATEGORIES:
        items = [m for m in index if m['category'] == category]
        if not items:
            continue
        lines += [f'## {category}', '', '| | Widget | |', '|---|---|---|']
        for m in items:
            thumb = f'<img src="images/widgets/{m["name"]}.gif" width="220">' if m['gif'] else ''
            summary = m['summary'].split('. ')[0].rstrip('.') + '.' if m['summary'] else ''
            lines.append(f'| {thumb} | [{m["name"]}](widgets/{m["name"]}.md) | {cell(summary)} |')
        lines.append('')
    lines += ['---', 'Generated by `tools/widget_docs.py`.', '']
    open(os.path.join(ROOT, 'docs', 'Widget-Reference.md'), 'w').write('\n'.join(lines))

    print(f'{len(index)} widget pages, {sum(m["gif"] for m in index)} with an animation, '
          f'{sum(m["undescribed"] for m in index)} options not described yet')


if __name__ == '__main__':
    main()
