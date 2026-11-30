"""
Building the front end with your own widgets and 3D objects.

The package ships a built front end (``dist/``), which needs nothing but Python. Widgets and 3D objects of your
own are JavaScript as well, so they have to be bundled into a front end. Two ways:

  development     ``GUI(..., frontend_extensions=['frontend/index.js'])`` runs the Vite development server with
                  your files; changes show after a reload of the page. Needs Node.js.
  self-contained  ``python -m bilbolab_gui.frontend build frontend/index.js --out frontend_dist`` builds a front
                  end that includes your files into one folder. ``GUI(..., frontend='frontend_dist')`` serves it.
                  Node.js is only needed for building, not where the program runs (e.g. on a Raspberry Pi).

An extension is a JavaScript module that imports from ``'bilbolab-gui'`` and registers its classes:

    import {Widget, registerWidget} from 'bilbolab-gui';
    class Gauge extends Widget { ... }
    registerWidget('gauge', Gauge);

Both ways need the front end's JavaScript libraries. In a clone of the repository with ``npm install`` done they
are in the package folder. Otherwise (the package installed with pip) the front-end sources are copied to a
working folder, ``~/.cache/bilbolab-gui/frontend``, and the libraries are installed there once; nothing is written
into the installed package. The working folder can be set with ``BILBOLAB_GUI_WORKDIR``.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
_IGNORE = shutil.ignore_patterns('node_modules', 'dist', '__pycache__', '*.pyc', '.vite')
BUILD_INFO = 'bilbolab-gui-frontend.json'


class FrontendError(RuntimeError):
    pass


def _npm() -> str:
    npm = shutil.which('npm')
    if npm is None:
        raise FrontendError("Building the front end with your own widgets needs Node.js (npm), which was not found. "
                            "Install it from https://nodejs.org, or use a front end built on another computer "
                            "(GUI(..., frontend='<folder>')).")
    return npm


def _hash(*files: str) -> str:
    digest = hashlib.sha256()
    for file in files:
        if os.path.exists(file):
            with open(file, 'rb') as f:
                digest.update(f.read())
    return digest.hexdigest()[:16]


def project_folder(log=print) -> str:
    """
    A front-end project with its libraries installed, to run Vite in: the package folder itself in a clone of the
    repository (after ``npm install``), else a working copy of the front-end sources.
    """
    if os.path.isdir(os.path.join(PACKAGE_DIR, 'node_modules')):
        return PACKAGE_DIR

    work = os.environ.get('BILBOLAB_GUI_WORKDIR') or os.path.join(os.path.expanduser('~'), '.cache', 'bilbolab-gui',
                                                                  'frontend')
    os.makedirs(work, exist_ok=True)
    # the sources of the installed version: copied every time, they are small and must match the Python side
    shutil.copytree(PACKAGE_DIR, work, ignore=_IGNORE, dirs_exist_ok=True)

    stamp = os.path.join(work, 'node_modules', '.bilbolab-gui-lock')
    wanted = _hash(os.path.join(work, 'package.json'), os.path.join(work, 'package-lock.json'))
    current = open(stamp).read().strip() if os.path.exists(stamp) else None
    if current != wanted:
        log(f"Installing the front end's JavaScript libraries in {work} (once; this takes a minute) ...")
        command = 'ci' if os.path.exists(os.path.join(work, 'package-lock.json')) else 'install'
        result = subprocess.run([_npm(), command, '--no-audit', '--no-fund'], cwd=work)
        if result.returncode != 0:
            raise FrontendError(f"npm {command} failed in {work}")
        with open(stamp, 'w') as f:
            f.write(wanted)
    return work


def extension_paths(extensions) -> list[str]:
    """Absolute paths of the extension entry files; raises if one does not exist."""
    paths = []
    for extension in extensions or []:
        path = os.path.abspath(os.fspath(extension))
        if os.path.isdir(path):
            path = os.path.join(path, 'index.js')
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Front-end extension not found: {path}")
        paths.append(path)
    return paths


def vite_environment(extensions) -> dict:
    """Environment variables that tell the Vite config (vite.config.js) about the extensions."""
    return {'BILBOLAB_GUI_EXTENSIONS': json.dumps(extension_paths(extensions))}


def build(extensions, out: str, log=print) -> str:
    """
    Build a self-contained front end with these extensions into the folder ``out`` (replaced if it exists).
    Serve it with ``GUI(..., frontend=out)`` or ``App(..., frontend=out)``.
    """
    out = os.path.abspath(out)
    paths = extension_paths(extensions)
    project = project_folder(log=log)
    env = {**os.environ, **vite_environment(paths), 'BILBOLAB_GUI_OUT_DIR': out}
    npx = shutil.which('npx') or os.path.join(os.path.dirname(_npm()), 'npx')
    log(f"Building the front end with {len(paths)} extension(s) into {out} ...")
    result = subprocess.run([npx, 'vite', 'build', '--emptyOutDir'], cwd=project, env=env)
    if result.returncode != 0:
        raise FrontendError('The front-end build failed; the messages above say why.')
    from bilbolab_gui import __version__ as version
    with open(os.path.join(out, BUILD_INFO), 'w') as f:
        json.dump({'bilbolab_gui': version, 'extensions': paths,
                   'built': datetime.datetime.now().isoformat(timespec='seconds')}, f, indent=1)
    log(f"Done. Use it with GUI(..., frontend={os.path.relpath(out)!r}).")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog='python -m bilbolab_gui.frontend',
                                     description='Build the bilbolab-gui front end with your own widgets.')
    commands = parser.add_subparsers(dest='command', required=True)
    build_command = commands.add_parser('build', help='build a self-contained front end')
    build_command.add_argument('extensions', nargs='*', help='JavaScript entry files (or folders with an index.js)')
    build_command.add_argument('--out', required=True, help='folder to build into (replaced)')
    commands.add_parser('setup', help='install the JavaScript libraries (done by build and dev automatically)')
    args = parser.parse_args(argv)
    try:
        if args.command == 'build':
            build(args.extensions, args.out)
        elif args.command == 'setup':
            print(f"Front-end project ready in {project_folder()}")
    except (FrontendError, FileNotFoundError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
