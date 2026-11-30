"""
Smoke test: build everything the documentation shows, without starting a server, to catch wrong names and
arguments.

    python tests/test_smoke.py
"""
import dataclasses
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bilbolab_gui import GUI, Category, Page, App, Folder, FolderPage, getHostIP
from bilbolab_gui.widgets import *
from bilbolab_gui.layout import Grid, Stack, Tabs, Collapsible
from bilbolab_gui.plots import RT_Plot_Widget, LinePlotWidget
from bilbolab_gui.map import MapWidget, Agent, Circle, Rectangle, Point, Line
from bilbolab_gui.scene3d import (BabylonWidget, BabylonVisualization, BabylonConfig, BabylonCamera,
                                  CheckeredFloor, Box, Cylinder, PathDrawing, BabylonBilbo)
from bilbolab_gui.cli import CLI, CommandSet, Command, CommandArgument

gui = GUI(id='demo', host='localhost', run_js=False)
category = Category(id='main', name='Main', icon='M'); gui.addCategory(category)
page = Page(id='home', name='Home'); category.addPage(page)
label = TextWidget(widget_id='label', text='Clicks: 0', font_size=16)
button = Button(widget_id='button', text='Click me', color=[0.2, 0.45, 0.7])
page.add(label, row=1, column=1, width=6, height=2); page.add(button, row=3, column=1, width=6, height=3)
for name in ('click', 'doubleClick', 'longClick', 'rightClick'): getattr(button.callbacks, name)
label.updateConfig(text='x'); button.updateConfig(text='Stop', color=[0.5, 0.15, 0.15])
item = ContextMenuItem(id='reset', name='Reset'); button.context_menu.addItem(item); item.callbacks.click
speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, increment=1, value=40, continuousUpdates=True)
number = DigitalNumberWidget(widget_id='doubled', title='Twice', value=80, min_value=0, max_value=200, increment=1, unit='m/s',
                             color_ranges=[{'min': 80, 'max': 100, 'color': [1, 0, 0]}])
page.add(speed, row=1, column=9, width=14, height=3); page.add(number, row=1, column=23, width=8, height=3)
number.value = 3.14; speed.value = 40
ms = MultiStateButton(id='mode', states=['OFF', 'ON'], color=[[.3,.3,.3],[.1,.5,.2]], title='Mode'); ms.updateConfig(state='ON')
cb = ConfirmButton(widget_id='c', text='x'); ClassicSliderWidget(widget_id='cs', value=3); RotaryDialWidget(widget_id='d', min_value=0, max_value=10, increment=1, value=2)
sel = MultiSelectWidget(widget_id='s', value='eco', options={'eco': {'label': 'Eco', 'color': [0.1,0.5,0.2]}}); sel.callbacks.selection_changed
chk = CheckboxWidget(widget_id='chk', value=True); chk.callbacks.changed
inp = InputWidget(widget_id='in', datatype='float', value=2.0, validator=lambda x: 0 <= x <= 10); inp.callbacks.value_changed
joy = JoystickWidget('joy'); joy.callbacks.position_changed
SparklineNumber(widget_id='sp', title='t', min_value=0, max_value=1); DigitalClockWidget(widget_id='clk')
StatusWidget(widget_id='st', elements={'a': StatusWidgetElement(label='A', color=[0,1,0], status='OK')}); LineScrollWidget(widget_id='ls')
CircleIndicator(widget_id='ci'); LoadingIndicator(widget_id='li'); ProgressIndicator(widget_id='pi', value=0.2); BatteryIndicatorWidget(widget_id='bi', value=0.5, voltage=16)
ConnectionIndicator(widget_id='co'); InternetIndicator(widget_id='ii'); NetworkIndicator(widget_id='ni'); JoystickIndicator(widget_id='ji')
up = UpdatableImageWidget(widget_id='up'); [getattr(up, n) for n in ('setFromFile', 'setFromArray', 'setFromPIL', 'setFromMatplotLib')]

@dataclasses.dataclass
class Settings:
    max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s', 'help': 'Top speed.'})
    shorten: bool = True
settings = Settings()
table = ParameterTable('settings', settings, title='Robot', show_title=True); table.callbacks.applied; table.refresh
lv = LogViewer('log', title='Log'); lv.add('x', level='warning', source='robot')
tl = Timeline('tl', title='T', window=60); tl.start_phase('Driving'); tl.end_phase(); tl.event('Goal')
sm = StateMachineWidget('sm', states={'a': 'A', 'b': 'B'}, transitions=[('a', 'b')]); sm.callbacks.mode_clicked
Callout(content='Saved', callout_type=CalloutType.SUCCESS, timeout=3); gui.callout_handler.add; gui.openPopup; gui.print
t = Table(widget_id='tab'); t.add_column(TextColumn(id='name', title='N', width=0.5)); t.add_column(CheckboxColumn(id='armed', title='A', width=0.5))

# layout
page2 = Page(id='layout', name='Layout'); category.addPage(page2)
side = Stack('side', direction='vertical', gap=6); page2.add(side, row=1, column=39, width=12, height=18)
drive = Grid('drive', rows=2, columns=2)
a, b, c = Button(widget_id='a', text='a'), Button(widget_id='b', text='b'), SliderWidget(widget_id='c2', title='c')
drive.add(a, row=1, column=1, width=1, height=1); drive.add(b, row=1, column=2, width=1, height=1); drive.add(c, row=2, column=1, width=2, height=1)
box = Collapsible('drive_box', title='Drive', child=drive); side.add(box, size=160); box.collapse(True)
side.add(TextWidget(widget_id='log_text', text='x'), grow=1)
views = Tabs('views'); p1 = TextWidget(widget_id='p1', text='1'); views.add(p1, title='Telemetry'); views.select(p1)
page2.add(views, row=1, column=1, width=38, height=18)

# bindings
class R: speed = 0.0; pitch = 0.1
r = R()
n1 = DigitalNumberWidget(widget_id='n1', value=0, min_value=0, max_value=9); n1.bind(r, 'speed', direction='to_widget')
n2 = DigitalNumberWidget(widget_id='n2', value=0, min_value=-90, max_value=90); n2.bind(r, 'pitch', direction='to_widget', rate=10, to_widget=lambda rad: round(math.degrees(rad), 1))
n3 = DigitalNumberWidget(widget_id='n3', value=0, min_value=0, max_value=20); n3.bind(lambda: 16.2)
g = SliderWidget(widget_id='g', title='g', min_value=0, max_value=1, value=0.7); g.bind(settings, 'max_speed')

# plots, map, 3D
plot = RT_Plot_Widget(widget_id='motion', plot_config={'title': 'Motion', 'x_axis_config': {'window_time': 20}, 'buffer_size': 600})
plot.plot.add_y_axis('speed', config={'label': 'Speed [m/s]', 'side': 'left', 'min': -1.5, 'max': 1.5})
plot.plot.add_y_axis('pitch', config={'label': 'Pitch [deg]', 'side': 'right', 'min': -30, 'max': 30, 'grid': False})
sp = plot.plot.add_timeseries('speed', config={'y_axis': 'speed', 'name': 'speed', 'color': [0.3, 0.65, 0.95, 1], 'width': 2})
tg = plot.plot.add_timeseries('target', config={'y_axis': 'speed', 'name': 'target', 'color': [0.8, 0.8, 0.8, 0.7], 'line_dash': [6, 4]})
sp.set_value
curve = LinePlotWidget(widget_id='curve', title='Step response'); curve.plot.add_y_axis('y', label='Amplitude', min=-1.2, max=1.2)
curve.plot.x_axis.set(min=0, max=10, ticks_mode='auto', label='Time [s]')
series = curve.plot.add_series('response', y_axis='y', width=2, color=[0.3, 0.8, 0.6]); series.set
mw = MapWidget(widget_id='map', limits={'x': [-2, 2], 'y': [-1.5, 1.5]}, origin=[0, 0], tiles=True, tile_size=0.5, show_grid=True, major_grid_size=1, minor_grid_size=0.5)
robot = Agent('robot', x=0, y=0, psi=0, color=[0, 0.7, 0.9, 1], size=0.09, name='Robot', show_trail=True); mw.map.addObject(robot)
mw.map.addObject(Circle('pillar', x=1, y=0.5, radius=0.2, color=[0.8, 0.4, 0.2, 0.5])); robot.update({'x': 0.4, 'y': 0.1, 'psi': 0.3})
for e in ('click', 'double_click', 'right_click', 'long_press'): getattr(mw.map.events, e).on
sw = BabylonWidget(widget_id='scene')
scene = BabylonVisualization(id='babylon', babylon_config={'title': 'Testbed'}, config=BabylonConfig(camera=BabylonCamera(name='Default', target=[0, 0, 0], alpha=-1.0, beta=1.0, radius=4.0)))
sw.set_babylon(scene); scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=8, tiles_y=6))
bx = Box('box', color=[0.8, 0.4, 0.25], size={'x': 0.3, 'y': 1.0, 'z': 0.3}); bx.setPosition(x=0.5, y=0, z=0.15); scene.addObject(bx)
rb = BabylonBilbo('robot', text='1', color=[0.0, 0.7, 0.9]); scene.addObject(rb); rb.set_state; scene.callbacks.floor_doubleclick.register; scene.start

# experiments
import tempfile
ex_dir = os.path.join(os.path.dirname(__file__), '..', 'examples', 'experiment_designer')
played = []
with tempfile.TemporaryDirectory() as tpl:
    ed = ExperimentDesignerWidget(widget_id='designer', actions=[os.path.join(ex_dir, 'actions', 'demo_rover.json'),
                                  {'id': 'extra', 'actions': {'ping': {'category': 'x', 'params': {}}}}],
                                  templates=tpl, on_play=lambda yaml, file_path, **_: played.append(yaml), transparent=True)
    cfg = ed.getConfiguration()
    assert [lib['id'] for lib in cfg['action_libraries']] == ['demo_rover', 'extra'] and 'move_to' in cfg['action_libraries'][0]['actions']
    ed.handleEvent({'event': 'create_folder', 'data': {'folder': 'mine'}})
    ed.handleEvent({'event': 'save_template', 'data': {'folder': 'mine', 'id': 't1', 'yaml': 'id: x\nactions:\n  - type: log\n'}})
    ed.handleEvent({'event': 'save_template', 'data': {'folder': '..', 'id': 'evil', 'yaml': 'id: x\n'}})  # refused
    templates = ed.getConfiguration()['templates']['program']['folders']
    assert templates['mine']['templates'][0]['id'] == 't1' and 'id: t1' in templates['mine']['templates'][0]['yaml']
    assert not os.path.exists(os.path.join(tpl, '..', 'evil.yaml'))
    ed.handleEvent({'event': 'play', 'data': {'yaml': 'id: e', 'file_path': None}}); assert played == ['id: e']
    ed.callbacks.stop; ed.set_mode; ed.set_action_states; ed.load_experiment; ed.connect_runner; ed.add_node
ev = ExperimentViewerWidget('viewer', presets=[{'label': 'P', 'fields': ['a.b']}]); ev.load_data({'samples': []}, 'r.json')
assert ev.getConfiguration()['presets'] == [[{'label': 'P', 'fields': ['a.b']}]]

# commands
def cmd_goto(x: float, y: float, speed: float = 0.5, slow: bool = False): return 'ok'
root = CommandSet(name='root', description='My commands'); root.addCommand(Command(name='status', function=lambda: 'fine', description='d'))
mission = CommandSet(name='mission', description='Where to drive')
mission.addCommand(Command(name='goto', function=cmd_goto, description='Drive to a point', arguments=[
    CommandArgument(name='x', type=float, short_name='x', description='x'), CommandArgument(name='y', type=float, short_name='y', description='y'),
    CommandArgument(name='speed', type=float, short_name='s', optional=True, default=0.5),
    CommandArgument(name='slow', type=bool, is_flag=True, optional=True, default=False)]))
root.addChild(mission); cli = CLI(id='cli', root=root, allow_set_change=True); gui.cli_terminal.setCLI(cli)
print('result', cli.runCommand('mission goto -x 1.5 -y 1 --slow', from_root=True))

# app
app = App(app_id='app', host='localhost', run_js_app=False)
rf = Folder('robot', name='Robot 1', color=[0.2, 0.35, 0.55]); app.addFolder(rf, row=1, column=1)
rf.add(Button(widget_id='start', text='Start'), row=1, column=1, width=2, height=1)
rf.add(SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, value=40), row=2, column=1, width=4, height=1)
dp = FolderPage('drive', name='Drive', rows=2, columns=6); rf.addPage(dp); app.setCLI(cli)

# events
import threading
from bilbolab_gui.events import Event, EventFlag, wait_for_events, on_events, AND, OR, TIMEOUT, pred_flag_equals
ev_a, ev_b = Button(widget_id='ev_a', text='a'), Button(widget_id='ev_b', text='b')
threading.Timer(0.2, lambda: ev_b.callbacks.click.call()).start()
data, match = wait_for_events(OR(ev_a.events.click, ev_b.events.click), timeout=3)
assert data is not TIMEOUT and match.caused_by(ev_b.events.click) and not match.caused_by(ev_a.events.click)
assert ev_a.events.click.wait(timeout=0.2)[0] is TIMEOUT
threading.Timer(0.2, lambda: speed.callbacks.value_changed.call(90.0)).start()
assert speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80, timeout=3)[0] == 90.0
lap = Event(id='lap', flags=EventFlag('robot', str))
threading.Timer(0.2, lambda: lap.set(data={'time': 12.4}, flags={'robot': 'bilbo1'})).start()
assert lap.wait(predicate=pred_flag_equals('robot', 'bilbo1'), timeout=3)[0] == {'time': 12.4}
print('smoke test passed')
