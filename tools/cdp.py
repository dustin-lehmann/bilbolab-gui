"""A minimal Chrome DevTools client: a headless Chrome of its own, for reading the page and recording widgets."""
from __future__ import annotations

import base64
import json
import atexit
import os
import shutil
import signal
import subprocess
import tempfile
import time
import urllib.request

import websocket

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


class Browser:
    def __init__(self, width=1440, height=900, port=9334):
        self.width, self.height = width, height
        self.ws = None
        self._closed = False
        self.profile = tempfile.mkdtemp(prefix='bilbolab-gui-chrome-')
        self.process = subprocess.Popen(
            [os.environ.get('CHROME', CHROME), '--headless=new', f'--remote-debugging-port={port}',
             f'--window-size={width},{height}', '--hide-scrollbars', '--force-device-scale-factor=1',
             f'--user-data-dir={self.profile}', '--no-first-run', '--mute-audio', 'about:blank'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        # a script that ends or fails without calling close() must not leave Chrome or its profile behind
        atexit.register(self.close)
        try:
            self._connect(width, height, port)
        except BaseException:
            self.close()
            raise

    def _connect(self, width, height, port):
        tabs = None
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json'))
                break
            except Exception:
                time.sleep(0.1)
        page = next(t for t in tabs if t['type'] == 'page')
        self.ws = websocket.create_connection(page['webSocketDebuggerUrl'], max_size=None)
        self._id = 0
        self.send('Page.enable')
        self.send('Runtime.enable')
        self.send('Emulation.setDeviceMetricsOverride', width=width, height=height, deviceScaleFactor=1, mobile=False)

    def send(self, method, **params):
        self._id += 1
        self.ws.send(json.dumps({'id': self._id, 'method': method, 'params': params}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get('id') == self._id:
                if 'error' in message:
                    raise RuntimeError(f'{method}: {message["error"]}')
                return message.get('result', {})

    def js(self, expression):
        result = self.send('Runtime.evaluate', expression=expression, returnByValue=True, awaitPromise=True)
        if 'exceptionDetails' in result:
            raise RuntimeError(result['exceptionDetails'].get('exception', {}).get('description', result))
        return result.get('result', {}).get('value')

    def goto(self, url, wait=6.0):
        self.send('Page.navigate', url=url)
        time.sleep(wait)

    def screenshot(self, path=None, clip=None, quality=90):
        params = {'format': 'png' if (path or '').endswith('.png') else 'jpeg'}
        if params['format'] == 'jpeg':
            params['quality'] = quality
        if clip:
            x, y, w, h = clip
            params['clip'] = {'x': x, 'y': y, 'width': w, 'height': h, 'scale': 1}
        data = base64.b64decode(self.send('Page.captureScreenshot', **params)['data'])
        if path:
            open(path, 'wb').write(data)
        return data

    def mouse(self, kind, x, y, button='left', clicks=1):
        pressed = {'left': 1, 'right': 2, 'none': 0}.get(button, 0)
        self.send('Input.dispatchMouseEvent', type=kind, x=x, y=y, button=button, clickCount=clicks,
                  buttons=0 if kind == 'mouseReleased' else pressed)

    def move(self, x, y):
        self.send('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y, button='none')

    def click(self, x, y, button='left'):
        self.move(x, y)
        self.mouse('mousePressed', x, y, button)
        self.mouse('mouseReleased', x, y, button)

    def drag(self, x0, y0, x1, y1, steps=12, seconds=0.5, hold=0.0):
        self.move(x0, y0)
        self.mouse('mousePressed', x0, y0)
        for i in range(1, steps + 1):
            self.send('Input.dispatchMouseEvent', type='mouseMoved', x=x0 + (x1 - x0) * i / steps,
                      y=y0 + (y1 - y0) * i / steps, button='left', buttons=1)
            time.sleep(seconds / steps)
        time.sleep(hold)
        self.mouse('mouseReleased', x1, y1)

    def type(self, text):
        for ch in text:
            self.send('Input.dispatchKeyEvent', type='char', text=ch)

    def key(self, key, code=None):
        for kind in ('rawKeyDown', 'keyUp'):
            self.send('Input.dispatchKeyEvent', type=kind, key=key, code=code or key,
                      windowsVirtualKeyCode={'Enter': 13, 'Escape': 27, 'Tab': 9}.get(key, 0))

    def close(self):
        if self._closed:
            return
        self._closed = True
        # Ask Chrome to quit by itself first: only then does it remove its own temporary files
        # (a killed Chrome leaves a copy of its app bundle in the system temp area on every start)
        if self.ws is not None:
            try:
                self.ws.settimeout(2)
                self.send('Browser.close')
            except Exception:
                pass
            try:
                self.ws.close()
            except Exception:
                pass
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        # Chrome starts helper processes; end the whole group, so none of them outlives the script
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(self.process.pid, sig)
                self.process.wait(timeout=5)
            except ProcessLookupError:
                break
            except Exception:
                continue
        shutil.rmtree(self.profile, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
