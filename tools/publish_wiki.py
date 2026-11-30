"""
Copy the documentation in docs/ into a clone of the GitHub wiki, with links rewritten for the wiki.

    git clone git@github.com:dustin-lehmann/bilbolab-gui.wiki.git /tmp/wiki
    python tools/publish_wiki.py /tmp/wiki
    cd /tmp/wiki && git add -A && git commit -m "..." && git push

docs/<Page>.md becomes the wiki page <Page>; docs/widgets/<Widget>.md becomes Widget-<Widget>. Images are linked
from the repository (raw.githubusercontent.com), because the wiki does not see the repository's files.
Home.md and _Sidebar.md in the wiki are written here as well.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
REPO = 'https://github.com/dustin-lehmann/bilbolab-gui'
RAW = 'https://raw.githubusercontent.com/dustin-lehmann/bilbolab-gui/main/docs/'

PAGES = [('Getting-Started', 'Getting started'), ('Pages-and-Categories', 'Pages and categories'), ('Widgets', 'Widgets'), ('Widget-Reference', 'Widget reference'), ('Your-Own-Widgets', 'Your own widgets'),
         ('Layout', 'Layout'), ('Callbacks-and-Bindings', 'Callbacks, events and bindings'),
         ('Terminal-and-Commands', 'Terminal and commands'), ('Phone-and-Tablet-App', 'Phone and tablet app'),
         ('Plots-Map-and-3D', 'Plots, map and 3D'), ('Looks', 'Looks'), ('Development', 'Working on the framework')]


def versioned(path: str) -> str:
    """Raw URL of a docs image with a hash of its content: GitHub's image cache keeps the old picture otherwise."""
    local = os.path.join(DOCS, path)
    if os.path.exists(local):
        return f'{RAW}{path}?v={hashlib.md5(open(local, "rb").read()).hexdigest()[:8]}'
    return f'{RAW}{path}'


def convert(text: str, in_widgets: bool) -> str:
    def image(match):
        alt, path = match.group(1), match.group(2)
        path = path[3:] if path.startswith('../') else path
        if in_widgets and not path.startswith('images/'):
            path = 'widgets/' + path
        return f'![{alt}]({versioned(path)})'

    text = re.sub(r'!\[([^\]]*)\]\((?!https?://)((?:\.\./)?images/[^)]+)\)', image, text)
    text = re.sub(r'<img src="(?!https?://)(?:\.\./)?(images/[^"]+)"', lambda m: f'<img src="{versioned(m.group(1))}"', text)

    def link(match):
        label, target, anchor = match.group(1), match.group(2), match.group(3) or ''
        if target.startswith(('http://', 'https://', '#')):
            return match.group(0)
        if target.startswith('legacy-look'):
            return f'[{label}]({REPO}/tree/main/docs/legacy-look)'
        name = os.path.splitext(os.path.basename(target))[0]
        widget = target.startswith('widgets/') or (in_widgets and not target.startswith('../'))
        return f'[{label}]({"Widget-" + name if widget else name}{anchor})'

    text = re.sub(r'(?<!!)\[([^\]]+)\]\(([^)#\s]+\.md|[^)#\s]+/)(#[^)]*)?\)', link, text)
    return text


def main(wiki: str):
    written = []
    for name in os.listdir(DOCS):
        if name.endswith('.md'):
            src = open(os.path.join(DOCS, name)).read()
            open(os.path.join(wiki, name), 'w').write(convert(src, in_widgets=False))
            written.append(name)
    widgets = os.path.join(DOCS, 'widgets')
    for name in sorted(os.listdir(widgets)):
        if name.endswith('.md'):
            src = open(os.path.join(widgets, name)).read()
            open(os.path.join(wiki, f'Widget-{name}'), 'w').write(convert(src, in_widgets=True))
            written.append(f'Widget-{name}')

    sidebar = ['**bilbolab-gui**', '', '- [Home](Home)'] + [f'- [{title}]({page})' for page, title in PAGES]
    sidebar += ['', f'[Repository]({REPO}) · [Examples]({REPO}/tree/main/examples)', '']
    open(os.path.join(wiki, '_Sidebar.md'), 'w').write('\n'.join(sidebar))
    print(f'{len(written)} pages written to {wiki}')


if __name__ == '__main__':
    main(sys.argv[1])
