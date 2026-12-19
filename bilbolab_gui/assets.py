"""
Your own textures and 3D models.

The front end loads a texture or model by file name from ``textures/`` and ``models/``. The package brings a few
generic ones (lib/assets). A project adds its own by naming a folder that contains ``textures/`` and/or ``models/``:

    my_project/assets/textures/carpet.png
    my_project/assets/models/my_robot.babylon

    gui = GUI(..., asset_folders=['my_project/assets'])          # or
    bilbolab_gui.assets.add_asset_folder('my_project/assets')    # before the GUI starts, once per process

or, without touching the code, the environment variable ``BILBOLAB_GUI_ASSETS`` (several folders separated like
PATH). A project's folders are searched first, in the order they were added, then the package's own files; so a
project can also replace a built-in texture. Any other file below such a folder is served the same way, by its
path relative to the folder.

It works with the built front end (served by Python) and with the Vite development server.
"""
from __future__ import annotations

import os
import posixpath
import urllib.parse

ENV_VARIABLE = 'BILBOLAB_GUI_ASSETS'
_folders: list[str] = []


def add_asset_folder(folder: str) -> str:
    """Register a folder with ``textures/`` and/or ``models/`` in it. Returns its absolute path."""
    folder = os.path.abspath(os.path.expanduser(str(folder)))
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Asset folder not found: {folder}")
    if folder not in _folders:
        _folders.append(folder)
    return folder


def asset_folders() -> list[str]:
    """All folders to search, in order: the registered ones, then those of BILBOLAB_GUI_ASSETS."""
    out = list(_folders)
    for folder in os.environ.get(ENV_VARIABLE, '').split(os.pathsep):
        folder = os.path.abspath(os.path.expanduser(folder)) if folder.strip() else ''
        if folder and os.path.isdir(folder) and folder not in out:
            out.append(folder)
    return out


def find_asset(url_path: str) -> str | None:
    """The file in an asset folder for a requested path such as '/textures/carpet.png', or None."""
    folders = asset_folders()
    if not folders:
        return None
    path = urllib.parse.unquote(url_path.split('?', 1)[0].split('#', 1)[0])
    parts = [p for p in posixpath.normpath('/' + path).split('/') if p]
    if not parts or any(p in ('..', '.') or p.startswith('.') for p in parts):
        return None
    for folder in folders:
        candidate = os.path.join(folder, *parts)
        if os.path.isfile(candidate) and os.path.realpath(candidate).startswith(os.path.realpath(folder) + os.sep):
            return candidate
    return None
