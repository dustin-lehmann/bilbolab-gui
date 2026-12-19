"""
Serving the front end.

There are two ways, chosen by ``run_frontend``:

  built    The package ships a built front end (the ``dist`` folder). A small web server in this process serves
           it. Nothing but Python is needed; this is what people who installed the package get.
  dev      The Vite development server (``npm run dev``), with hot reload. Used when the JavaScript libraries are
           installed (``npm install`` was run in the package folder), which is the case for people who work on
           the front end itself.

``BILBOLAB_GUI_FRONTEND=built`` or ``=dev`` forces one of them.

The connection settings (websocket host and ports) reach the page as ``runtime-config.js``, which sets
``window.__BILBOLAB_GUI__``. In dev mode Vite passes the same values as environment variables instead.
"""
from __future__ import annotations

import base64
import functools
import http.server
import json
import mimetypes
import os
import threading

from bilbolab_gui.assets import asset_folders, find_asset
from bilbolab_gui.utils.js.vite import run_vite_app

# pages that are reachable without ".html", as with the Vite dev server
PAGES = {'/': '/index.html', '/gui': '/gui.html', '/app': '/app.html'}


class _Handler(http.server.SimpleHTTPRequestHandler):
    runtime_config: dict = {}

    def do_GET(self):
        path = self.path.split('?', 1)[0].split('#', 1)[0]
        if path.endswith('/runtime-config.js'):
            body = ('window.__BILBOLAB_GUI__ = ' + json.dumps(self.runtime_config) + ';\n').encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/javascript')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
            return
        if path.rstrip('/') in PAGES or path in PAGES:
            query = self.path[len(path):]
            self.path = PAGES.get(path, PAGES.get(path.rstrip('/'))) + query
        super().do_GET()

    def translate_path(self, path):
        # a project's own textures and models (bilbolab_gui.assets) come before the files of the front end
        return find_asset(path) or super().translate_path(path)

    def end_headers(self):
        # the pages are small and change with the package version: do not let the browser keep an old one
        if self.path.split('?', 1)[0].endswith('.html'):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, format, *args):  # quiet: the GUI has its own logging
        pass


class StaticFrontend:
    """The built front end, served from a thread. Has ``terminate()`` like the process of the dev server."""

    def __init__(self, directory: str, host: str, port: int, runtime_config: dict):
        handler = type('Handler', (_Handler,), {'runtime_config': runtime_config})
        self.server = http.server.ThreadingHTTPServer(
            (host, port), functools.partial(handler, directory=directory))
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def terminate(self):
        self.server.shutdown()
        self.server.server_close()

    kill = terminate


def frontend_mode(project_path: str) -> str:
    """'built' or 'dev' for this front-end project (see the top of this file)."""
    wanted = os.environ.get('BILBOLAB_GUI_FRONTEND', '').lower()
    has_built = os.path.isfile(os.path.join(project_path, 'dist', 'gui.html'))
    has_dev = os.path.isdir(os.path.join(project_path, 'node_modules'))
    if wanted in ('built', 'dev'):
        return wanted
    if has_dev:
        return 'dev'
    if has_built:
        return 'built'
    raise FileNotFoundError(
        f"No front end found in {project_path}: there is neither a built one (dist/) nor the JavaScript libraries "
        f"for the development server (node_modules/). Run 'npm install' and 'npm run build' in that folder.")


def logo_data_uri(path: str | None) -> str | None:
    """The image file as a data: URI, so the page can show it in both modes without serving the file."""
    if not path:
        return None
    if path.startswith(('data:', 'http://', 'https://')):
        return path
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Logo not found: {path}")
    kind = mimetypes.guess_type(path)[0] or 'image/png'
    with open(path, 'rb') as f:
        return f'data:{kind};base64,' + base64.b64encode(f.read()).decode()


def run_frontend(project_path: str, host: str = 'localhost', port: int = 8400, env_vars: dict | None = None,
                 print_link: bool = False, frontend: str | None = None, extensions=None, logo: str | None = None,
                 icon: str | None = None):
    """
    Serve the front end and return something with ``terminate()``.

    :param env_vars: the connection settings, e.g. ``{'WS_HOST': ..., 'WS_PORT': ..., 'WS_PORT_APP': ...}``
    :param frontend: folder of a front end built with ``python -m bilbolab_gui.frontend build`` (served as it is)
    :param extensions: your own JavaScript entry files: runs the Vite development server with them
    :param logo: image file shown instead of BILBOLab's logo
    :param icon: image file for the browser tab (favicon) instead of BILBO's
    """
    env_vars = dict(env_vars or {})
    logo = logo_data_uri(logo)
    if logo:
        env_vars['LOGO'] = logo
    icon = logo_data_uri(icon)
    if icon:
        env_vars['ICON'] = icon

    if frontend:
        directory = os.path.abspath(frontend)
        if not os.path.isfile(os.path.join(directory, 'gui.html')):
            raise FileNotFoundError(f"{directory} is not a built front end (no gui.html). Build one with "
                                    f"'python -m bilbolab_gui.frontend build ... --out {frontend}'.")
        return _static(directory, host, port, env_vars, print_link)

    if extensions:
        from bilbolab_gui import frontend as frontend_build
        project = frontend_build.project_folder()
        return run_vite_app(project, host=host, port=port, env_vars=env_vars, print_link=print_link,
                            extra_env={**frontend_build.vite_environment(extensions), **_asset_environment()})

    if frontend_mode(project_path) == 'dev':
        return run_vite_app(project_path, host=host, port=port, env_vars=env_vars, print_link=print_link,
                            extra_env=_asset_environment())
    return _static(os.path.join(project_path, 'dist'), host, port, env_vars, print_link)


def _asset_environment() -> dict:
    """The asset folders for the Vite config (vite.config.js serves them before its public folder)."""
    return {'BILBOLAB_GUI_ASSET_FOLDERS': json.dumps(asset_folders())}


def _static(directory: str, host: str, port: int, env_vars: dict, print_link: bool):
    config = {key.lower(): value for key, value in env_vars.items()}  # ws_host, ws_port, ws_port_app, logo, icon
    served = StaticFrontend(directory, host, port, config)
    if print_link:
        print(f"Front end at http://{host}:{port}/")
    return served
