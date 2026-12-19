"""
Announcing a running GUI in the local network, so that clients can find it without knowing its address (the Mac app
in tools/macos-app connects to "its" GUI this way).

Every ANNOUNCE_INTERVAL the GUI sends a small JSON message as UDP broadcast to ANNOUNCE_PORT, on the network of its
host address (and to the machine itself):

    {"type": "bilbolab-gui", "v": 1, "event": "alive", "id": "crazyflie_application", "name": "CrazyflieLab",
     "url": "http://192.168.2.161:8400/gui", "host": "192.168.2.161", "port": 8400, "instance": "<random>"}

On close it sends the same with "event": "bye". Listeners treat a GUI as gone after a few missed messages.
Broadcasts stay in the local network segment (routers do not pass them on).
"""
from __future__ import annotations

import ipaddress
import json
import socket
import threading
import uuid

import psutil

from bilbolab_gui.settings import UDP_PORT_ANNOUNCE

ANNOUNCE_PORT = UDP_PORT_ANNOUNCE
ANNOUNCE_INTERVAL = 2.0  # s


def broadcast_addresses(host: str) -> list[str]:
    """Where to send: the broadcast address of the interface that has `host`, plus the machine itself."""
    targets = ['127.0.0.1']
    try:
        for addresses in psutil.net_if_addrs().values():
            for a in addresses:
                if a.family == socket.AF_INET and a.address == host and a.netmask:
                    network = ipaddress.IPv4Network(f'{a.address}/{a.netmask}', strict=False)
                    targets.append(str(network.broadcast_address))
    except Exception:
        pass
    if len(targets) == 1 and host not in ('127.0.0.1', 'localhost', '0.0.0.0'):
        targets.append('255.255.255.255')  # interface not found: the general broadcast
    return targets


class GUIAnnouncer:

    def __init__(self, gui_id: str, name: str, host: str, port: int, path: str = '/gui'):
        self.message = {'type': 'bilbolab-gui', 'v': 1, 'id': gui_id, 'name': name,
                        'url': f'http://{host}:{port}{path}', 'host': host, 'port': port,
                        'instance': uuid.uuid4().hex[:12]}
        self.targets = broadcast_addresses(host)
        self._stop = threading.Event()
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self._thread = threading.Thread(target=self._task, daemon=True, name='GUI announce')

    def start(self):
        self._thread.start()

    def stop(self):
        if self._stop.is_set():
            return
        self._stop.set()
        self._send('bye')
        self._socket.close()

    def _task(self):
        while not self._stop.is_set():
            self._send('alive')
            self._stop.wait(ANNOUNCE_INTERVAL)

    def _send(self, event: str):
        data = json.dumps({**self.message, 'event': event}).encode()
        for target in self.targets:
            try:
                self._socket.sendto(data, (target, ANNOUNCE_PORT))
            except OSError:
                pass  # network down or socket closed: try again next time
