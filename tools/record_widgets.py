"""
Record one short animated GIF per widget for the widget reference: docs/images/widgets/<Widget>.gif.

It starts a GUI with one page per widget (a "studio"), lets Python change the widgets the way a program would,
drives a headless Chrome over the page to click and drag where a person would, and crops the frames to the
widget. Needs Chrome and ffmpeg.

    python tools/record_widgets.py                 # all widgets
    python tools/record_widgets.py Button Tabs     # only these
"""
from __future__ import annotations

import dataclasses
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.environ.setdefault('BILBOLAB_GUI_FRONTEND', 'built')

from cdp import Browser  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'images', 'widgets')
FPS = 10
SECONDS = 6.0
G, R, B, A, GREY = [0.15, 0.45, 0.2], [0.5, 0.15, 0.15], [0.2, 0.35, 0.55], [0.5, 0.42, 0.1], [0.27, 0.28, 0.32]


# === THE STUDIO: one page per widget, and what Python does with it ====================================================
def studio():
    """(name, category, size (w, h) in cells, build(page) -> widget, animate(widget, t) or None, actions)."""
    from bilbolab_gui import widgets as W, layout as L
    from bilbolab_gui.widgets import StatusWidgetElement
    from bilbolab_gui.plots import RT_Plot_Widget, LinePlotWidget
    from bilbolab_gui.map import MapWidget, Agent, Circle, Rectangle, Point
    from bilbolab_gui.scene3d import BabylonWidget, BabylonVisualization, BabylonCamera, BabylonConfig, \
        CheckeredFloor, Box, Cylinder, BabylonBilbo, PathDrawing

    s = {}

    def entry(name, category, size, build, animate=None, actions=(), seconds=SECONDS, gif_width=520, colors=96,
              dither='bayer:bayer_scale=4'):
        s[name] = dict(name=name, category=category, size=size, build=build, animate=animate, actions=actions,
                       seconds=seconds, gif_width=gif_width, colors=colors, dither=dither)

    # --- buttons -----------------------------------------------------------------------------------------------------
    def build_button(page):
        w = W.Button(widget_id='w', text='Start', color=G)
        count = [0]

        def on_click(*a, **k):
            count[0] += 1
            w.updateConfig(text=f'Clicked {count[0]}×')
        w.callbacks.click.register(on_click)
        return w
    entry('Button', 'Buttons', (10, 3), build_button, actions=[('click', 0.5, 0.5, t) for t in (1.0, 2.6, 4.2)])

    def build_msb(page):
        w = W.MultiStateButton(id='w', states=['OFF', 'ON', 'AUTO'], title='Mode', color=[GREY, G, B])

        def step(button, *a, **k):
            st = button.states
            button.updateConfig(state=st[(st.index(button.state) + 1) % len(st)])
        w.callbacks.click.register(step)
        return w
    entry('MultiStateButton', 'Buttons', (10, 4), build_msb, actions=[('click', 0.5, 0.5, t) for t in (1.0, 2.4, 3.8)])

    def build_confirm(page):
        w = W.ConfirmButton(widget_id='w', text='Reset', confirm_text='Click again', color=R)
        w.callbacks.click.register(lambda *a, **k: w.updateConfig(text='Done'))
        return w
    entry('ConfirmButton', 'Buttons', (10, 3), build_confirm, actions=[('click', 0.5, 0.5, 1.0), ('click', 0.5, 0.5, 2.2)])

    # --- inputs ------------------------------------------------------------------------------------------------------
    entry('SliderWidget', 'Inputs', (14, 3),
          lambda p: W.SliderWidget(widget_id='w', title='Speed', min_value=0, max_value=100, increment=1, value=20,
                                   continuousUpdates=True, color=[0.3, 0.5, 0.7]),
          actions=[('drag', 0.2, 0.6, 0.85, 0.6, 1.0, 1.4), ('drag', 0.85, 0.6, 0.45, 0.6, 3.4, 1.2)])
    entry('ClassicSliderWidget', 'Inputs', (14, 2),
          lambda p: W.ClassicSliderWidget(widget_id='w', title='Gain:', value=20, increment=5, title_position='left',
                                          valuePosition='right'),
          actions=[('drag_thumb', 0.85, 1.0, 1.4), ('drag_thumb', 0.45, 3.4, 1.2)])
    entry('RotaryDialWidget', 'Inputs', (6, 6),
          lambda p: W.RotaryDialWidget(widget_id='w', title='Heading', min_value=-90, max_value=90, increment=5,
                                       value=0, continuousUpdates=True, dialColor=[0.4, 0.7, 0.9], dialWidth=6),
          actions=[('drag', 0.5, 0.42, 0.85, 0.3, 1.0, 1.2), ('drag', 0.85, 0.3, 0.2, 0.35, 3.0, 1.6)])

    def build_select(page):
        return W.MultiSelectWidget(widget_id='w', title='Profile:', title_position='left', value='normal',
                                   options={'normal': {'label': 'Normal', 'color': [0.3, 0.3, 0.4]},
                                            'sport': {'label': 'Sport', 'color': [0.6, 0.3, 0.1]},
                                            'eco': {'label': 'Eco', 'color': [0.1, 0.5, 0.2]}})

    def animate_select(w, t):
        w.value = ['normal', 'sport', 'eco'][int(t / 1.5) % 3]
    entry('MultiSelectWidget', 'Inputs', (12, 2), build_select, animate_select)
    entry('CheckboxWidget', 'Inputs', (12, 2),
          lambda p: W.CheckboxWidget(widget_id='w', title='Speed limiter:', title_position='left', value=True),
          actions=[('click', 0.9, 0.5, t) for t in (1.0, 2.5, 4.0)])
    entry('InputWidget', 'Inputs', (14, 2),
          lambda p: W.InputWidget(widget_id='w', title='Gain 0–10:', title_position='left', datatype='float',
                                  value=2.5, validator=lambda x: 0 <= x <= 10, inputFieldWidth='90px',
                                  inputFieldPosition='right'),
          actions=[('type_field', '7.5', 0.9), ('type_field', '42', 3.4)])
    entry('JoystickWidget', 'Inputs', (8, 8), lambda p: W.JoystickWidget('w', title='Drive', show_values=True),
          actions=[('drag_circle', 0.5, 0.5, 1.0, 3.6)])

    # --- displays ----------------------------------------------------------------------------------------------------
    entry('DigitalNumberWidget', 'Displays', (8, 3),
          lambda p: W.DigitalNumberWidget(widget_id='w', title='Speed', value=0, min_value=0, max_value=99,
                                          increment=0.01, unit='m/s'),
          lambda w, t: setattr(w, 'value', round(abs(12 * math.sin(t / 1.6)), 2)))
    entry('SparklineNumber', 'Displays', (8, 3),
          lambda p: W.SparklineNumber(widget_id='w', title='Pitch', min_value=-30, max_value=30, increment=0.1,
                                      unit='deg', show_unused_digits=False),
          lambda w, t: setattr(w, 'value', round(20 * math.sin(t * 2.2) * math.cos(t / 2), 1)))

    def build_clock(page):
        return W.DigitalClockWidget(widget_id='w', display_format='HH:mm:ss')
    entry('DigitalClockWidget', 'Displays', (10, 3), build_clock, None, actions=[('python', 'clock')])

    def animate_text(w, t):
        w.updateConfig(text=['Press Start', 'Planning a path …', 'Driving to (1.5, 1.0)', 'Arrived'][int(t / 1.5) % 4])
    entry('TextWidget', 'Displays', (12, 2), lambda p: W.TextWidget(widget_id='w', text='Press Start', font_size=14),
          animate_text)

    def build_status(page):
        return W.StatusWidget(widget_id='w', elements={
            'imu': StatusWidgetElement(label='IMU', color=[0.1, 0.7, 0.2], status='OK'),
            'link': StatusWidgetElement(label='Link', color=[0.1, 0.7, 0.2], status='5 GHz'),
            'tracking': StatusWidgetElement(label='Tracking', color=[0.8, 0.7, 0.1], status='Searching')})

    def animate_status(w, t):
        locked = int(t / 1.5) % 2 == 1
        w.elements['tracking'].status = 'Locked' if locked else 'Searching'
        w.elements['tracking'].color = [0.1, 0.7, 0.2] if locked else [0.8, 0.7, 0.1]
        w.updateConfig()
    entry('StatusWidget', 'Displays', (12, 4), build_status, animate_status)

    def animate_feed(w, t):
        if int(t * 10) % 8 == 0:
            w.addLine(random.choice(['Lap done', 'Planning a path', 'Goal reached', 'Battery 15.8 V']),
                      color=random.choice([[0.85, 0.85, 0.9, 1], [0.6, 0.85, 0.65, 1], [0.95, 0.7, 0.3, 1]]))
    entry('LineScrollWidget', 'Displays', (14, 6),
          lambda p: W.LineScrollWidget(widget_id='w', font_size=10, include_time_stamp=True), animate_feed)

    test_card = os.path.join(ROOT, 'examples', 'assets', 'test_card.png')
    entry('ImageWidget', 'Displays', (10, 6),
          lambda p: W.ImageWidget(widget_id='w', image=test_card, fit='contain', parse_local_image=True))

    def animate_image(w, t):
        if int(t * 10) % 5 == 0:
            from examples.media.media_example import _make_gradient_data_uri
            w.updateImage(_make_gradient_data_uri(96, 72, t / 2))
    entry('UpdatableImageWidget', 'Displays', (10, 6), lambda p: W.UpdatableImageWidget(widget_id='w', fit='contain'),
          animate_image)

    # --- indicators --------------------------------------------------------------------------------------------------
    def animate_circle(w, t):
        w.updateConfig(color=[[0.2, 0.85, 0.3], [0.9, 0.75, 0.1], [0.9, 0.3, 0.25]][int(t / 1.2) % 3])
    entry('CircleIndicator', 'Indicators', (4, 4), lambda p: W.CircleIndicator(widget_id='w', color=[0.2, 0.85, 0.3],
                                                                               size=55), animate_circle)
    entry('LoadingIndicator', 'Indicators', (4, 4), lambda p: W.LoadingIndicator(widget_id='w', color=[0.5, 0.7, 0.9],
                                                                                 spinning=True))

    def animate_progress(w, t):
        f = (t % 4) / 4
        w.value = f
        w.updateConfig(label=f'{int(f * 100)}%')
    entry('ProgressIndicator', 'Indicators', (14, 2), lambda p: W.ProgressIndicator(
        widget_id='w', value=0.0, title='Lap', label='0%', type='linear', direction='horizontal'), animate_progress)

    def animate_battery(w, t):
        f = 1 - (t % 6) / 6
        w.updateConfig(value=f, voltage=round(14.4 + 2.4 * f, 1))
    entry('BatteryIndicatorWidget', 'Indicators', (5, 3), lambda p: W.BatteryIndicatorWidget(
        widget_id='w', value=0.9, voltage=16.4, show='percentage'), animate_battery)
    entry('ConnectionIndicator', 'Indicators', (4, 4), lambda p: W.ConnectionIndicator(widget_id='w'),
          lambda w, t: w.setValue(['high', 'medium', 'low'][int(t / 1.2) % 3]))
    entry('InternetIndicator', 'Indicators', (4, 4), lambda p: W.InternetIndicator(widget_id='w'),
          lambda w, t: w.setValue(int(t / 1.5) % 2 == 0))
    entry('NetworkIndicator', 'Indicators', (4, 4), lambda p: W.NetworkIndicator(widget_id='w'),
          lambda w, t: w.setValue(int(t / 1.5) % 2 == 0))
    entry('JoystickIndicator', 'Indicators', (4, 4), lambda p: W.JoystickIndicator(widget_id='w'),
          lambda w, t: w.setValue(int(t / 1.5) % 2 == 0))

    # --- tables ------------------------------------------------------------------------------------------------------
    def build_table(page):
        t = W.Table(widget_id='w')
        t.add_column(W.TextColumn(id='name', title='Robot', width=0.22, font_align='left'))
        t.add_column(W.NumberColumn(id='volt', title='Battery [V]', increment=0.1, width=0.18, align='right'))
        t.add_column(W.SliderColumn(id='load', title='Load', min_value=0, max_value=100, increment=1, width=0.25))
        t.add_column(W.CheckboxColumn(id='armed', title='Armed', width=0.12))
        t.add_column(W.IndicatorColumn(id='link', title='Link', width=0.11))
        t.add_column(W.ButtonColumn(id='ping', title='', width=0.12))
        lab = W.TableGroup(id='lab', title='Testbed', title_color='white', collapsible=True,
                           group_color=[0.2, 0.55, 1.0, 0.9])
        t.items[lab.id] = lab
        lab._table = t
        t._rows = [lab.make_row(name=n, volt=v, load=l, armed=a, link=[[0.1, 0.7, 0.2, 0.9], 'ok'], ping='Ping')
                   for n, v, l, a in (('bilbo1', 16.4, 42, True), ('bilbo2', 15.9, 35, True), ('frodo1', 11.7, 10, False))]
        return t

    def animate_table(w, t):
        if int(t * 10) % 5 == 0:
            w._rows[0]['volt'].set(round(16.4 - 0.1 * (t % 8), 1))
            w._rows[1]['load'].set(int(40 + 30 * math.sin(t)))
            weak = int(t) % 3 == 0
            w._rows[2]['link'].set([[0.8, 0.7, 0.1, 0.9] if weak else [0.1, 0.7, 0.2, 0.9], 'weak' if weak else 'ok'])
    entry('Table', 'Tables', (26, 6), build_table, animate_table)

    @dataclasses.dataclass
    class Settings:
        max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s'})
        gain: float = dataclasses.field(default=2.5, metadata={'min': 0, 'max': 10})
        mode: str = dataclasses.field(default='smooth', metadata={'choices': ['smooth', 'direct']})
        limiter: bool = True
    settings = Settings()

    def build_params(page):
        w = W.ParameterTable('w', settings, title='Robot', show_title=True)
        return w

    def animate_params(w, t):
        if int(t * 10) % 12 == 0:
            settings.gain = round(2 + 3 * abs(math.sin(t / 2)), 1)
            settings.limiter = int(t / 3) % 2 == 0
            w.refresh()
    entry('ParameterTable', 'Tables', (14, 8), build_params, animate_params)

    # --- feedback ----------------------------------------------------------------------------------------------------
    def animate_log(w, t):
        if int(t * 10) % 6 == 0:
            level = random.choice(['info', 'info', 'warning', 'error', 'debug'])
            w.add(f'A {level} message', level=level, source=random.choice(['robot', 'planner', 'gui']))
    entry('LogViewer', 'Feedback', (16, 8), lambda p: W.LogViewer('w', title='Log'), animate_log)

    phases = ['Planning', 'Driving', 'Arrived']

    def animate_timeline(w, t):
        k = int(t * 10)
        if k % 12 == 0:
            name = phases[(k // 12) % 3]
            w.start_phase(name, color={'Planning': [0.8, 0.65, 0.2], 'Driving': [0.2, 0.7, 0.35],
                                       'Arrived': [0.36, 0.61, 0.86]}[name])
        if k % 17 == 5:
            w.event('Goal', color=[0.36, 0.61, 0.86])
    entry('Timeline', 'Feedback', (18, 4), lambda p: W.Timeline('w', title='Mission', window=15), animate_timeline)

    def build_machine(page):
        return W.StateMachineWidget('w', states={'idle': ('Idle', [0.5, 0.5, 0.5]),
                                                 'armed': ('Armed', [0.8, 0.65, 0.2]),
                                                 'running': ('Running', [0.2, 0.7, 0.35]),
                                                 'done': ('Done', [0.36, 0.61, 0.86])},
                                    transitions=[('idle', 'armed'), ('armed', 'running'), ('running', 'done'),
                                                 ('done', 'idle')])
    entry('StateMachineWidget', 'Feedback', (16, 5), build_machine,
          lambda w, t: w.set_state(['idle', 'armed', 'running', 'done'][int(t / 1.3) % 4]))

    # --- plots, map, 3D ----------------------------------------------------------------------------------------------
    def build_rt(page):
        w = RT_Plot_Widget(widget_id='w', plot_config={'title': 'Signals', 'x_axis_config': {'window_time': 8}})
        w.plot.add_y_axis('y', config={'label': 'Value', 'min': -1.5, 'max': 1.5})
        w._sine = w.plot.add_timeseries('sine', config={'y_axis': 'y', 'name': 'sine', 'color': [0.3, 0.65, 0.95, 1],
                                                        'width': 2})
        w._square = w.plot.add_timeseries('square', config={'y_axis': 'y', 'name': 'square',
                                                            'color': [0.8, 0.8, 0.8, 0.7], 'line_dash': [6, 4]})
        return w

    def animate_rt(w, t):
        v = math.sin(t * 2.5)
        w._sine.set_value(v)
        w._square.set_value(1.0 if v >= 0 else -1.0)
    entry('RT_Plot_Widget', 'Plots', (22, 8), build_rt, animate_rt)

    def build_line(page):
        w = LinePlotWidget(widget_id='w', title='Square wave from harmonics')
        w.plot.add_y_axis('y', label='Amplitude', min=-1.4, max=1.4)
        w.plot.x_axis.set(min=0, max=360, ticks_mode='auto', label='Angle [deg]')
        w._series = w.plot.add_series('wave', y_axis='y', width=2, color=[0.3, 0.8, 0.6])
        w._n = 0
        return w

    def animate_line(w, t):
        n = 1 + int(t / 0.8) % 7
        if n != w._n:
            w._n = n
            w._series.set([(d, round(sum(math.sin(k * math.radians(d)) / k for k in range(1, 2 * n, 2)) * 4 / math.pi,
                                     3)) for d in range(0, 361, 4)])
    entry('LinePlotWidget', 'Plots', (18, 8), build_line, animate_line)

    def build_map(page):
        w = MapWidget(widget_id='w', limits={'x': [-2, 2], 'y': [-1.5, 1.5]}, origin=[0, 0], tiles=True,
                      tile_size=0.5, show_grid=True, major_grid_size=1, minor_grid_size=0.5,
                      initial_display_center=[0, 0], initial_display_zoom=0.9)
        m = w.map
        m.addObject(Circle('pillar', x=-0.9, y=0.5, radius=0.25, color=[0.78, 0.42, 0.25, 0.55],
                           border_color=[0.78, 0.42, 0.25, 1], border_width=2, show_name=False))
        m.addObject(Rectangle('box', x=0.8, y=-0.5, width=0.9, height=0.25, psi=0.5, color=[0.78, 0.42, 0.25, 0.55],
                              border_color=[0.78, 0.42, 0.25, 1], border_width=2))
        m.addObject(Point('goal', x=1.3, y=0.9, color=[1, 0.8, 0, 1], size=0.06, shape='diamond', name='Goal',
                          border_width=0))
        w._agent = Agent('robot', x=1.2, y=0, psi=math.pi / 2, color=[0, 0.7, 0.9, 1], size=0.09, name='Robot',
                         show_trail=True)
        m.addObject(w._agent)
        return w

    def animate_map(w, t):
        a = t * 0.9
        w._agent.update({'x': 1.2 * math.cos(a), 'y': 0.9 * math.sin(a), 'psi': a + math.pi / 2})
    entry('MapWidget', 'Map and 3D', (22, 12), build_map, animate_map)

    def build_scene(page):
        """A walled 3 x 2 m arena: a pillar in the middle, blocks in the corners, two robots on paths that miss both."""
        w = BabylonWidget(widget_id='w')
        scene = BabylonVisualization(id='doc_babylon', babylon_config={'title': ''}, config=BabylonConfig(
            camera=BabylonCamera(name='Default', target=[0, 0, -0.1], alpha=math.radians(-62), beta=math.radians(50),
                                 radius=2.75, radius_upper_limit=12.0)))
        w.set_babylon(scene)
        scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=6, tiles_y=4, color1=[0.42, 0.42, 0.42],
                                       color2=[0.52, 0.52, 0.52]))
        wall = [0.33, 0.36, 0.42]
        for name, x, y, sx, sy in (('wall_n', 0, 1.0, 3.1, 0.05), ('wall_s', 0, -1.0, 3.1, 0.05),
                                   ('wall_e', 1.5, 0, 0.05, 2.0), ('wall_w', -1.5, 0, 0.05, 2.0)):
            part = Box(name, color=wall, size={'x': sx, 'y': sy, 'z': 0.22})
            part.setPosition(x=x, y=y, z=0.11)
            scene.addObject(part)
        pillar = Cylinder('pillar', color=[0.78, 0.42, 0.25], diameter=0.3, height=0.3)
        pillar.setPosition(x=0, y=0, z=0.15)
        scene.addObject(pillar)
        for k, (x, y) in enumerate(((1.25, 0.75), (-1.25, 0.75), (1.25, -0.75), (-1.25, -0.75))):
            block = Box(f'block{k}', color=[0.78, 0.42, 0.25], size={'x': 0.25, 'y': 0.25, 'z': 0.2})
            block.setPosition(x=x, y=y, z=0.1)
            scene.addObject(block)
        w._robot = BabylonBilbo('robot', text='1', color=[0.0, 0.7, 0.9])
        scene.addObject(w._robot)
        w._robot2 = BabylonBilbo('robot2', text='2', color=[0.9, 0.55, 0.1])
        scene.addObject(w._robot2)
        # fading trails: the last two seconds of each robot's way
        w._trails = [PathDrawing('trail1', pathColor=[0.0, 0.7, 0.9, 0.9], pathWidth=0.02),
                     PathDrawing('trail2', pathColor=[0.9, 0.55, 0.1, 0.9], pathWidth=0.02)]
        for trail in w._trails:
            scene.addObject(trail)
        w._scene = scene
        w._done = set()
        scene.start()
        return w

    # The robots' lanes: robot 1 circles the pillar, robot 2 drives the outer lane the other way
    def lane1(t):
        a = t * 1.0
        return 0.55 * math.cos(a), 0.4 * math.sin(a), math.atan2(0.4 * math.cos(a), -0.55 * math.sin(a))

    def lane2(t):
        b = -t * 0.7 + 1.0
        return 1.1 * math.cos(b), 0.72 * math.sin(b), math.atan2(-0.72 * math.cos(b), 1.1 * math.sin(b))

    def camera(target=(0, 0, -0.1), alpha=-62, beta=50, radius=2.75):
        return BabylonCamera(name='tour', target=list(target), alpha=math.radians(alpha), beta=math.radians(beta),
                             radius=radius, radius_upper_limit=12.0)

    def animate_scene(w, t):
        x1, y1, psi1 = lane1(t)
        x2, y2, psi2 = lane2(t)
        w._robot.set_state(x=x1, y=y1, theta=0.12 + 0.05 * math.sin(t * 4), psi=psi1)
        w._robot2.set_state(x=x2, y=y2, theta=0.1 + 0.05 * math.sin(t * 3 + 1), psi=psi2)
        for trail, lane in zip(w._trails, (lane1, lane2)):
            trail.setPoints([lane(t - k * 0.05)[:2] for k in range(40, -1, -1)])

        # A camera tour, each step once: orbit, fly in and follow robot 1, top view, back to the start
        scene = w._scene

        def step(name, at, action):
            if t >= at and name not in w._done:
                w._done.add(name)
                action()

        def orbit():
            scene.set_camera(camera())
            scene.animate_camera(camera(alpha=-25), duration=2.8, easing='smoothstep')
            scene.set_label('mode', 'Overview', x=0.03, y=0.06, font_size=13)

        def fly_in():
            x, y, _ = lane2(t + 1.2)       # where robot 2 will be when the flight ends
            scene.animate_camera(camera(target=(x, y, 0.1), alpha=-75, beta=40, radius=1.15), duration=1.2)
            scene.set_label('mode', 'Following robot 2', x=0.03, y=0.06, font_size=13)

        def top_view():
            scene.stop_following()
            scene.animate_camera(camera(target=(0, 0, 0), alpha=-90, beta=1, radius=2.6), duration=1.5)
            scene.set_label('mode', 'Top view', x=0.03, y=0.06, font_size=13)

        def back():
            scene.animate_camera(camera(), duration=1.5)
            scene.set_label('mode', 'Overview', x=0.03, y=0.06, font_size=13)

        step('orbit', 0.0, orbit)
        step('fly_in', 3.0, fly_in)
        step('follow', 4.2, lambda: scene.center_camera_on(w._robot2))
        step('top', 6.8, top_view)
        step('back', 9.2, back)
    entry('BabylonWidget', 'Map and 3D', (22, 12), build_scene, animate_scene, seconds=11.0,
          gif_width=440, colors=64, dither='none')

    # --- layout ------------------------------------------------------------------------------------------------------
    def build_grid(page):
        g = L.Grid('w', rows=2, columns=4)
        for i in range(8):
            g.add(W.Button(widget_id=f'k{i}', text=str(i + 1), color=[G, B, A, GREY][i % 4]), row=1 + i // 4,
                  column=1 + i % 4, width=1, height=1)
        return g
    entry('Grid', 'Layout', (14, 4), build_grid, actions=[('click', 0.12, 0.25, 1.0), ('click', 0.62, 0.75, 2.5)])

    def build_stack(page):
        st = L.Stack('w', direction='vertical', gap=6)
        st.add(W.TextWidget(widget_id='a', text='size=60', font_size=12), size=60)
        st.add(W.TextWidget(widget_id='b', text='grow=1', font_size=12), grow=1)
        st.add(W.TextWidget(widget_id='c', text='grow=2', font_size=12), grow=2)
        return st
    entry('Stack', 'Layout', (10, 8), build_stack)

    def build_tabs(page):
        tabs = L.Tabs('w')
        tabs._children = []
        for title, color in (('Telemetry', B), ('Map', G), ('Fleet', A)):
            child = W.Button(widget_id=title.lower(), text=f'{title} view', color=color)
            tabs.add(child, title=title)
            tabs._children.append(child)
        return tabs
    entry('Tabs', 'Layout', (16, 6), build_tabs, lambda w, t: w.select(w._children[int(t / 1.5) % 3]))

    def build_collapsible(page):
        st = L.Stack('w', direction='vertical', gap=6)
        inner = L.Grid('inner', rows=2, columns=2)
        for i in range(4):
            inner.add(W.Button(widget_id=f'b{i}', text=f'Button {i + 1}', color=B), row=1 + i // 2, column=1 + i % 2,
                      width=1, height=1)
        st._fold = L.Collapsible('fold', title='Drive', child=inner)
        st.add(st._fold, size=160)
        st.add(W.TextWidget(widget_id='below', text='Takes the space when the section above is folded',
                            font_size=11), grow=1)
        return st
    entry('Collapsible', 'Layout', (12, 8), build_collapsible, lambda w, t: w._fold.collapse(int(t / 1.6) % 2 == 1))

    # --- groups ------------------------------------------------------------------------------------------------------
    def build_group(page):
        g = W.Widget_Group(group_id='w', rows=2, columns=4, title='Indicators (Widget_Group)', show_title=True,
                           border_color=[0.36, 0.61, 0.86])
        g._link = W.ConnectionIndicator(widget_id='link')
        g.addWidget(g._link, row=1, column=1, width=2, height=2)
        g.addWidget(W.InternetIndicator(widget_id='internet'), row=1, column=3, width=2, height=2)
        return g
    entry('Widget_Group', 'Groups', (12, 5), build_group,
          lambda w, t: w._link.setValue(['high', 'medium', 'low'][int(t / 1.2) % 3]))

    def build_pages(page):
        tabs = W.GroupPageWidget(group_id='w', group_bar_style='buttons')
        for letter, color in (('A', B), ('B', [0.5, 0.3, 0.6])):
            tab = W.PagedWidgetGroup(group_id=f'tab_{letter.lower()}', title=f'Tab {letter}')
            tab.addWidget(W.TextWidget(widget_id=f't{letter}', text=f'Content of tab {letter}', font_size=11),
                          row=1, column=1, width=10, height=3)
            tab.addWidget(W.Button(widget_id=f'b{letter}', text=f'Button {letter}', color=color), row=5, column=1,
                          width=4, height=2)
            tabs.addGroup(tab)
        return tabs
    entry('GroupPageWidget', 'Groups', (14, 7), build_pages,
          actions=[('click_text', 'Tab B', 1.4), ('click_text', 'Tab A', 3.6)])
    return s


# === RECORDING ========================================================================================================
def ffmpeg_gif(frames_dir: str, out: str, width: int, colors: int = 96, dither: str = 'bayer:bayer_scale=4'):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i',
                    os.path.join(frames_dir, 'f%04d.png'), '-vf',
                    f'scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];'
                    f'[b][p]paletteuse=dither={dither}:diff_mode=rectangle', '-loop', '0', out], check=True)


def record(names=None):
    from bilbolab_gui import GUI, Category, Page, getHostIP
    host = getHostIP()
    gui = GUI(id='studio', host=host, run_js=True)
    items = studio()
    if names:
        items = {k: v for k, v in items.items() if k in names}
    categories = {}
    for item in items.values():
        cat = item['category']
        if cat not in categories:
            categories[cat] = Category(id=cat.lower().replace(' ', '_'), name=cat)
            gui.addCategory(categories[cat])
        page = Page(id=item['name'].lower(), name=item['name'][:14])
        categories[cat].addPage(page)
        item['page'] = page
        item['widget'] = item['build'](page)
        w, h = item['size']
        page.add(item['widget'], row=2, column=2, width=w, height=h)
    gui.start()

    active = {'name': None, 't0': time.time()}

    def animate():
        while True:
            name = active['name']
            if name and items[name]['animate']:
                try:
                    items[name]['animate'](items[name]['widget'], time.time() - active['t0'])
                except Exception as e:
                    print('animate', name, e)
            time.sleep(0.1)
    threading.Thread(target=animate, daemon=True).start()

    os.makedirs(OUT, exist_ok=True)
    browser = Browser(width=1600, height=900, port=9351)
    try:
        browser.goto(f'http://{host}:8400/gui?theme=modern', wait=7)
        # a GUI that thinks another browser window is open asks which one to use: take this one
        browser.js("""(() => { const b = [...document.querySelectorAll('button')].find(e => /use this instance/i
            .test(e.textContent)); if (b) b.click(); return !!b; })()""")
        for _ in range(30):  # wait until the categories are there
            if browser.js("document.querySelectorAll('.category-button').length") >= len(categories):
                break
            time.sleep(0.5)
        else:
            browser.screenshot(os.path.join(tempfile.gettempdir(), 'record_widgets_start.png'))
            raise RuntimeError('The categories did not appear; see record_widgets_start.png in the temp folder')
        for name, item in items.items():
            cat = item['category']
            cx, cy = browser.js(f"""(() => {{
                const b = [...document.querySelectorAll('.category-button')].find(e =>
                    (e.querySelector('.category-button__text') || e).textContent.trim() === {cat!r});
                const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }})()""")
            browser.click(cx, cy)
            time.sleep(1.5)
            cx, cy = browser.js(f"""(() => {{
                const t = [...document.querySelectorAll('*')].filter(e => e.textContent.trim() === {item['page'].name!r}
                    && e.getBoundingClientRect().y < 90 && e.getBoundingClientRect().y > 30
                    && e.getBoundingClientRect().width > 0).pop();
                const r = t.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }})()""")
            browser.click(cx, cy)
            time.sleep(3.0)
            if name == 'DigitalClockWidget':
                item['widget'].set(0)
                item['widget'].start()
            if os.environ.get('RECORD_DEBUG'):
                browser.screenshot(os.path.join(os.environ['RECORD_DEBUG'], f'page_{name}.jpg'))
            rect = browser.js("""(() => {
                const items = [...document.querySelectorAll('.gridItem')].filter(e => e.offsetParent
                    && e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().y < 600
                    && e.getBoundingClientRect().x > 190 && !e.closest('.terminal, #terminal-container')
                    && !e.parentElement.closest('.gridItem'));
                const best = items.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height
                    - a.getBoundingClientRect().width * a.getBoundingClientRect().height)[0];
                const r = best.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()""")
            x, y, w, h = rect
            pad = 10
            clip = (max(0, x - pad), max(0, y - pad), w + 2 * pad, h + 2 * pad)
            browser.move(1590, 890)
            frames = tempfile.mkdtemp(prefix='widget-frames-')
            active.update(name=name, t0=time.time())
            plan = sorted(item['actions'], key=lambda a: a[-2] if a[0] in ('drag', 'drag_thumb') else a[-1]
                          if a[0] != 'python' else 0)
            gens = []
            start = time.time()
            n = 0
            while time.time() - start < item['seconds']:
                t = time.time() - start
                for action in list(plan):
                    at = action[-1] if action[0] in ('click', 'click_text', 'type_field') else \
                        action[-2] if action[0] in ('drag', 'drag_thumb', 'drag_circle') else 0
                    if action[0] == 'drag_circle':
                        at = action[3]
                    if t >= at and action[0] != 'python':
                        plan.remove(action)
                        gens.append(perform(browser, action, (x, y, w, h)))
                for g in list(gens):
                    try:
                        next(g)
                    except StopIteration:
                        gens.remove(g)
                    except Exception as e:  # an action that does not fit: record the widget anyway
                        print(f'{name}: action failed: {e}')
                        gens.remove(g)
                browser.screenshot(os.path.join(frames, f'f{n:04d}.png'), clip=clip)
                n += 1
                time.sleep(max(0.0, start + n / FPS - time.time()))
            active['name'] = None
            out = os.path.join(OUT, f'{name}.gif')
            ffmpeg_gif(frames, out, min(item['gif_width'], int(clip[2])), item['colors'], item['dither'])
            shutil.rmtree(frames, ignore_errors=True)
            print(f'{name:24} {n} frames  {os.path.getsize(out) / 1e3:.0f} kB')
    finally:
        browser.close()
        gui.close() if hasattr(gui, 'close') else None


def perform(b, action, rect):
    """A browser action as a generator: one step per frame."""
    x, y, w, h = rect
    kind = action[0]
    if kind == 'click':
        _, fx, fy, _ = action
        px, py = x + fx * w, y + fy * h
        b.move(px, py)
        yield
        b.mouse('mousePressed', px, py)
        yield
        b.mouse('mouseReleased', px, py)
        yield
        b.move(1590, 890)
    elif kind == 'click_text':
        _, text, _ = action
        b.js(f"""[...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim()
            === {text!r} && e.getBoundingClientRect().width > 0).pop().click(); 1""")
        yield
    elif kind in ('drag', 'drag_thumb'):
        if kind == 'drag':
            _, fx0, fy0, fx1, fy1, _, seconds = action
        else:
            _, fx1, _, seconds = action
            thumb = b.js("""(() => {
                const h = [...document.querySelectorAll('.csHandle')].find(e => e.offsetParent).getBoundingClientRect();
                const t = [...document.querySelectorAll('.csSliderContainer')].find(e => e.offsetParent).getBoundingClientRect();
                return [h.x + h.width / 2, h.y + h.height / 2, t.x, t.width]; })()""")
            fx0 = (thumb[0] - x) / w
            fy0 = fy1 = (thumb[1] - y) / h
            fx1 = (thumb[2] + fx1 * thumb[3] - x) / w
        steps = max(2, int(seconds * FPS))
        x0, y0, x1, y1 = x + fx0 * w, y + fy0 * h, x + fx1 * w, y + fy1 * h
        b.move(x0, y0)
        b.mouse('mousePressed', x0, y0)
        yield
        for i in range(1, steps + 1):
            s = 0.5 - 0.5 * math.cos(math.pi * i / steps)
            b.send('Input.dispatchMouseEvent', type='mouseMoved', x=x0 + (x1 - x0) * s, y=y0 + (y1 - y0) * s,
                   button='left', buttons=1)
            yield
        b.mouse('mouseReleased', x1, y1)
        yield
        b.move(1590, 890)
    elif kind == 'drag_circle':
        _, fx, fy, _, seconds = action
        cx, cy = x + fx * w, y + fy * h
        r = min(w, h) * 0.22
        steps = int(seconds * FPS)
        b.move(cx, cy)
        b.mouse('mousePressed', cx, cy)
        yield
        for i in range(1, steps + 1):
            a = 2 * math.pi * i / steps * 1.5
            k = min(1.0, i / 6)
            b.send('Input.dispatchMouseEvent', type='mouseMoved', x=cx + k * r * math.sin(a), y=cy - k * r * math.cos(a),
                   button='left', buttons=1)
            yield
        b.mouse('mouseReleased', cx, cy)
        yield
        b.move(1590, 890)
    elif kind == 'type_field':
        _, text, _ = action
        b.js("""(() => { const f = [...document.querySelectorAll('input[type=text], input:not([type])')]
            .filter(e => e.offsetParent && !e.closest('.terminal'))[0]; f.focus(); f.select(); return 1; })()""")
        yield
        for ch in text:
            b.type(ch)
            yield
        yield
        b.key('Enter')
        yield


if __name__ == '__main__':
    record(set(sys.argv[1:]) or None)
    os._exit(0)
