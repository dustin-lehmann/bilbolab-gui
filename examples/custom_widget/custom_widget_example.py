"""
Your own widget and 3D object, and your own logo.

The gauge (gauge.py + frontend/gauge.js) and the beacon (beacon.py + frontend/beacon.js) are not part of the
package. Their JavaScript is bundled with the front end in one of two ways:

    # development: the Vite server with the files in frontend/ (needs Node.js); reload the page after a change
    python -m examples.custom_widget.custom_widget_example

    # self-contained: build once, then run anywhere without Node.js
    python -m bilbolab_gui.frontend build examples/custom_widget/frontend --out examples/custom_widget/frontend_dist
    python -m examples.custom_widget.custom_widget_example --built
"""
import math
import os
import sys
import time

from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.widgets import TextWidget
from bilbolab_gui.scene3d import BabylonWidget, BabylonVisualization, BabylonCamera, BabylonConfig, CheckeredFloor

from examples.custom_widget.gauge import Gauge
from examples.custom_widget.beacon import Beacon

HERE = os.path.dirname(os.path.abspath(__file__))

if '--built' in sys.argv:
    front_end = {'frontend': os.path.join(HERE, 'frontend_dist')}
else:
    front_end = {'frontend_extensions': [os.path.join(HERE, 'frontend', 'index.js')]}

gui = GUI(id='custom', host=getHostIP(), run_js=True, options={'logo_path': os.path.join(HERE, 'frontend', 'logo.svg')},
          **front_end)
category = Category(id='lab', name='Lab', icon='L')
gui.addCategory(category)
page = Page(id='home', name='Home')
category.addPage(page)

# --- the widget ---------------------------------------------------------------------------------------------------
speed = Gauge(widget_id='speed', title='Speed', unit='%', value=0)
battery = Gauge(widget_id='battery', title='Battery', unit='%', value=80, color=[0.3, 0.75, 0.45])
page.add(speed, row=1, column=1, width=10, height=6)
page.add(battery, row=7, column=1, width=10, height=6)
hint = TextWidget(widget_id='hint', text='Click a gauge', font_size=12)
page.add(hint, row=13, column=1, width=10, height=2)
speed.callbacks.clicked.register(lambda value: hint.updateConfig(text=f'Speed gauge clicked at {value:.0f} %'))
battery.callbacks.clicked.register(lambda value: hint.updateConfig(text=f'Battery gauge clicked at {value:.0f} %'))

# --- the 3D object ------------------------------------------------------------------------------------------------
scene = BabylonVisualization(id='beacons', babylon_config={'title': ''}, config=BabylonConfig(
    camera=BabylonCamera(target=[0, 0, 0], alpha=-1.25, beta=0.9, radius=2.1)))
page.add(BabylonWidget(widget_id='scene', babylon=scene), row=1, column=12, width=30, height=16)
scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=6, tiles_y=4))
beacons = [Beacon('beacon_a', x=-1.0, y=0.6), Beacon('beacon_b', x=1.0, y=-0.6, color=(0.2, 0.75, 1.0)),
           Beacon('rover', color=(0.95, 0.35, 0.3), height=0.25)]
for beacon in beacons:
    scene.addObject(beacon)

gui.start()
t0 = time.time()
while True:
    t = time.time() - t0
    speed.value = 50 + 45 * math.sin(t * 0.8)
    battery.value = max(0.0, 80 - t * 0.5)
    beacons[2].set(x=0.9 * math.cos(t * 0.6), y=0.55 * math.sin(t * 0.6))
    beacons[0].set(active=int(t / 2) % 2 == 0)
    time.sleep(0.1)
