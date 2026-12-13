"""Short usage examples for the widget reference (tools/widget_docs.py). Each assumes `page` and `gui` exist."""

EXAMPLES = {
    'Button': '''from bilbolab_gui.widgets import Button

start = Button(widget_id='start', text='Start', color=[0.15, 0.45, 0.2])
page.add(start, row=1, column=1, width=6, height=2)
start.callbacks.click.register(lambda *args, **kwargs: robot.start())
start.updateConfig(text='Running', color=[0.2, 0.35, 0.55])''',
    'MultiStateButton': '''from bilbolab_gui.widgets import MultiStateButton

mode = MultiStateButton(id='mode', states=['OFF', 'ON', 'AUTO'], title='Mode',
                        color=[[0.3, 0.3, 0.33], [0.15, 0.45, 0.2], [0.2, 0.35, 0.55]])
page.add(mode, row=1, column=1, width=6, height=3)

def next_state(button, *args, **kwargs):        # a click does not change the state by itself
    states = button.states
    button.updateConfig(state=states[(states.index(button.state) + 1) % len(states)])

mode.callbacks.click.register(next_state)''',
    'ConfirmButton': '''from bilbolab_gui.widgets import ConfirmButton

reset = ConfirmButton(widget_id='reset', text='Reset', confirm_text='Really reset?', color=[0.5, 0.15, 0.15])
page.add(reset, row=1, column=1, width=6, height=2)
reset.callbacks.click.register(lambda *args, **kwargs: robot.reset())   # only after the second click''',
    'SliderWidget': '''from bilbolab_gui.widgets import SliderWidget

speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, increment=1, value=40,
                     continuousUpdates=True)
page.add(speed, row=1, column=1, width=12, height=2)
speed.callbacks.value_changed.register(lambda value, *args, **kwargs: robot.set_speed(value / 100))
speed.value = 60          # from Python''',
    'ClassicSliderWidget': '''from bilbolab_gui.widgets import ClassicSliderWidget

gain = ClassicSliderWidget(widget_id='gain', title='Gain:', title_position='left', valuePosition='right',
                           min_value=0, max_value=100, increment=5, value=30)
page.add(gain, row=1, column=1, width=12, height=1)
gain.callbacks.value_changed.register(lambda value, *args, **kwargs: print(value))''',
    'RotaryDialWidget': '''from bilbolab_gui.widgets import RotaryDialWidget

heading = RotaryDialWidget(widget_id='heading', title='Heading', min_value=-90, max_value=90, increment=5,
                           value=0, continuousUpdates=True, dialColor=[0.4, 0.7, 0.9])
page.add(heading, row=1, column=1, width=4, height=4)
heading.callbacks.value_changed.register(lambda value, *args, **kwargs: robot.set_heading(value))''',
    'MultiSelectWidget': '''from bilbolab_gui.widgets import MultiSelectWidget

profile = MultiSelectWidget(widget_id='profile', title='Profile:', title_position='left', value='normal',
                            options={'normal': {'label': 'Normal', 'color': [0.3, 0.3, 0.4]},
                                     'eco': {'label': 'Eco', 'color': [0.1, 0.5, 0.2]}})
page.add(profile, row=1, column=1, width=10, height=1)
profile.callbacks.selection_changed.register(lambda value, *args, **kwargs: print('profile', value))''',
    'CheckboxWidget': '''from bilbolab_gui.widgets import CheckboxWidget

limiter = CheckboxWidget(widget_id='limiter', title='Speed limiter:', title_position='left', value=True)
page.add(limiter, row=1, column=1, width=10, height=1)
limiter.callbacks.changed.register(lambda value, *args, **kwargs: print('limiter', value))''',
    'InputWidget': '''from bilbolab_gui.widgets import InputWidget

gain = InputWidget(widget_id='gain', title='Gain 0–10:', title_position='left', datatype='float', value=2.5,
                   validator=lambda x: 0 <= x <= 10, inputFieldWidth='80px')
page.add(gain, row=1, column=1, width=10, height=1)
gain.callbacks.value_changed.register(lambda value, *args, **kwargs: print('gain', value))''',
    'JoystickWidget': '''from bilbolab_gui.widgets import JoystickWidget

stick = JoystickWidget('stick', title='Drive', show_values=True)
page.add(stick, row=1, column=1, width=8, height=8)
stick.callbacks.position_changed.register(lambda x, y, *args, **kwargs: robot.drive(forward=y, turn=x))''',
    'ColorPickerWidget': '''from bilbolab_gui.widgets import ColorPickerWidget

picker = ColorPickerWidget(widget_id='led_color', value=[1.0, 0.5, 0.0], title='Colour',
                           swatches=[[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]], max_updates_per_second=10)
page.add(picker, row=1, column=1, width=10, height=8)
picker.callbacks.value_changed.register(lambda value, *args, **kwargs: robot.set_led(value))  # [r, g, b], 0..1
picker.value = [0.2, 0.4, 1.0]                             # from Python: does not call value_changed''',
    'DigitalNumberWidget': '''from bilbolab_gui.widgets import DigitalNumberWidget

speed = DigitalNumberWidget(widget_id='speed', title='Speed', value=0, min_value=0, max_value=9,
                            increment=0.01, unit='m/s')
page.add(speed, row=1, column=1, width=6, height=3)
speed.value = 0.42                                         # from your loop
speed.bind(robot, 'speed', direction='to_widget')          # or keep it in sync''',
    'SparklineNumber': '''from bilbolab_gui.widgets import SparklineNumber

pitch = SparklineNumber(widget_id='pitch', title='Pitch', min_value=-30, max_value=30, increment=0.1,
                        unit='deg', show_unused_digits=False)
page.add(pitch, row=1, column=1, width=6, height=3)
pitch.value = 4.2''',
    'DigitalClockWidget': '''from bilbolab_gui.widgets import DigitalClockWidget

clock = DigitalClockWidget(widget_id='clock', display_format='HH:mm:ss')
page.add(clock, row=1, column=1, width=10, height=3)
gui.start()
clock.set(0)
clock.start()          # runs in the browser; stop() and set(seconds) from Python''',
    'TextWidget': '''from bilbolab_gui.widgets import TextWidget

note = TextWidget(widget_id='note', text='Press Start', font_size=14)
page.add(note, row=1, column=1, width=10, height=2)
note.updateConfig(text='Running')''',
    'StatusWidget': '''from bilbolab_gui.widgets import StatusWidget, StatusWidgetElement

status = StatusWidget(widget_id='status', elements={
    'imu': StatusWidgetElement(label='IMU', color=[0.1, 0.7, 0.2], status='OK'),
    'tracking': StatusWidgetElement(label='Tracking', color=[0.8, 0.7, 0.1], status='Searching'),
})
page.add(status, row=1, column=1, width=10, height=4)
status.elements['tracking'].status = 'Locked'
status.elements['tracking'].color = [0.1, 0.7, 0.2]
status.updateConfig()''',
    'LineScrollWidget': '''from bilbolab_gui.widgets import LineScrollWidget

feed = LineScrollWidget(widget_id='feed', font_size=10, include_time_stamp=True)
page.add(feed, row=1, column=1, width=14, height=8)
feed.addLine('Lap 1 done')
feed.addLine('Battery low', color=[0.95, 0.7, 0.3, 1])''',
    'ImageWidget': '''from bilbolab_gui.widgets import ImageWidget

photo = ImageWidget(widget_id='photo', image='images/setup.png', fit='contain', parse_local_image=True)
page.add(photo, row=1, column=1, width=12, height=8)''',
    'UpdatableImageWidget': '''from bilbolab_gui.widgets import UpdatableImageWidget

view = UpdatableImageWidget(widget_id='view', fit='contain')
page.add(view, row=1, column=1, width=12, height=8)
view.setFromArray(frame)                    # a numpy image, e.g. from a camera
view.setFromMatplotLib(fig)                 # or a matplotlib figure''',
    'CircleIndicator': '''from bilbolab_gui.widgets import CircleIndicator

lamp = CircleIndicator(widget_id='lamp', color=[0.2, 0.85, 0.3], size=55)
page.add(lamp, row=1, column=1, width=2, height=2)
lamp.updateConfig(color=[0.9, 0.3, 0.25], blinking=True)''',
    'LoadingIndicator': '''from bilbolab_gui.widgets import LoadingIndicator

busy = LoadingIndicator(widget_id='busy', color=[0.5, 0.7, 0.9], spinning=False)
page.add(busy, row=1, column=1, width=2, height=2)
busy.updateConfig(spinning=True)''',
    'ProgressIndicator': '''from bilbolab_gui.widgets import ProgressIndicator

lap = ProgressIndicator(widget_id='lap', title='Lap', value=0.0, label='0%', type='linear')
page.add(lap, row=1, column=1, width=12, height=2)
lap.value = 0.4
lap.updateConfig(label='40%')''',
    'BatteryIndicatorWidget': '''from bilbolab_gui.widgets import BatteryIndicatorWidget

battery = BatteryIndicatorWidget(widget_id='battery', value=0.8, voltage=16.2, show='percentage')
page.add(battery, row=1, column=1, width=4, height=2)
battery.updateConfig(value=0.35, voltage=15.1)''',
    'ConnectionIndicator': '''from bilbolab_gui.widgets import ConnectionIndicator

link = ConnectionIndicator(widget_id='link')
page.add(link, row=1, column=1, width=2, height=2)
link.setValue('medium')        # 'high', 'medium' or 'low'
''',
    'InternetIndicator': '''from bilbolab_gui.widgets import InternetIndicator

internet = InternetIndicator(widget_id='internet')
page.add(internet, row=1, column=1, width=2, height=2)
internet.setValue(False)''',
    'NetworkIndicator': '''from bilbolab_gui.widgets import NetworkIndicator

network = NetworkIndicator(widget_id='network')
page.add(network, row=1, column=1, width=2, height=2)
network.setValue(True)''',
    'JoystickIndicator': '''from bilbolab_gui.widgets import JoystickIndicator

pad = JoystickIndicator(widget_id='pad')
page.add(pad, row=1, column=1, width=2, height=2)
pad.setValue(True)             # a gamepad is connected''',
    'Table': '''from bilbolab_gui.widgets import Table, TableGroup, TextColumn, NumberColumn, CheckboxColumn

table = Table(widget_id='fleet')
table.add_column(TextColumn(id='name', title='Robot', width=0.4))
table.add_column(NumberColumn(id='volt', title='Battery [V]', increment=0.1, width=0.3))
table.add_column(CheckboxColumn(id='armed', title='Armed', width=0.3))
lab = TableGroup(id='lab', title='Testbed', collapsible=True)
table.items[lab.id] = lab
lab._table = table
row = lab.make_row(name='bilbo1', volt=16.4, armed=True)
page.add(table, row=1, column=1, width=30, height=8)
row['volt'].set(16.1)''',
    'ParameterTable': '''import dataclasses
from bilbolab_gui.widgets import ParameterTable

@dataclasses.dataclass
class Settings:
    max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s'})
    limiter: bool = True

settings = Settings()
table = ParameterTable('settings', settings, title='Robot', show_title=True)
page.add(table, row=1, column=1, width=14, height=6)
table.callbacks.applied.register(lambda changes, *args, **kwargs: print(changes))''',
    'LogViewer': '''from bilbolab_gui.widgets import LogViewer

log = LogViewer('log', title='Log')
page.add(log, row=1, column=1, width=16, height=10)
log.add('Planning a path', level='info', source='robot')
log.follow_loggers(minimum_level='WARNING')       # also show the framework's log lines''',
    'Timeline': '''from bilbolab_gui.widgets import Timeline

timeline = Timeline('timeline', title='Mission', window=60)
page.add(timeline, row=1, column=1, width=20, height=4)
timeline.start_phase('Driving', color=[0.2, 0.7, 0.35])
timeline.event('Goal')
timeline.end_phase()''',
    'StateMachineWidget': '''from bilbolab_gui.widgets import StateMachineWidget

machine = StateMachineWidget('machine', states={'idle': 'Idle', 'armed': 'Armed', 'running': 'Running'},
                             transitions=[('idle', 'armed'), ('armed', 'running'), ('running', 'idle')])
page.add(machine, row=1, column=1, width=18, height=5)

def on_click(widget, mode_id, *args, **kwargs):
    if machine.can_go_to(mode_id):
        machine.set_state(mode_id)

machine.callbacks.mode_clicked.register(on_click)''',
    'ExperimentDesignerWidget': '''from bilbolab_gui.widgets import ExperimentDesignerWidget

def on_play(yaml, file_path, **kwargs):
    print(yaml)                           # the experiment as YAML: hand it to your experiment runner

designer = ExperimentDesignerWidget('designer',
                                    actions='my_robot_actions.json',     # a JSON file, a dict, or a list of them
                                    templates='experiment_templates',    # <folder>/<category>/<name>.yaml
                                    on_play=on_play)
page.add(designer, row=1, column=1, width=50, height=18)''',
    'ExperimentViewerWidget': '''from bilbolab_gui.widgets import ExperimentViewerWidget

viewer = ExperimentViewerWidget('viewer', presets=[{'label': 'Position', 'fields': ['state.x', 'state.y']}])
page.add(viewer, row=1, column=1, width=50, height=18)
viewer.load_file('results/run_3.json')     # or viewer.load_data(result_dict)''',
    'RT_Plot_Widget': '''from bilbolab_gui.plots import RT_Plot_Widget

plot = RT_Plot_Widget(widget_id='motion', plot_config={'title': 'Motion', 'x_axis_config': {'window_time': 20}})
plot.plot.add_y_axis('speed', config={'label': 'Speed [m/s]', 'min': 0, 'max': 1.5})
speed = plot.plot.add_timeseries('speed', config={'y_axis': 'speed', 'name': 'speed', 'color': [0.3, 0.65, 0.95, 1]})
page.add(plot, row=1, column=1, width=24, height=10)
speed.set_value(robot.speed)          # in your loop''',
    'LinePlotWidget': '''from bilbolab_gui.plots import LinePlotWidget

curve = LinePlotWidget(widget_id='curve', title='Step response')
curve.plot.add_y_axis('y', label='Amplitude', min=-1.2, max=1.2)
curve.plot.x_axis.set(min=0, max=10, label='Time [s]')
series = curve.plot.add_series('response', y_axis='y', width=2, color=[0.3, 0.8, 0.6])
page.add(curve, row=1, column=1, width=20, height=10)
series.set([(0, 0), (1, 0.6), (2, 0.9), (3, 1.0)])''',
    'MapWidget': '''from bilbolab_gui.map import MapWidget, Agent, Circle

map_widget = MapWidget(widget_id='map', limits={'x': [-2, 2], 'y': [-1.5, 1.5]}, tiles=True, tile_size=0.5)
the_map = map_widget.map
robot = Agent('robot', x=0, y=0, psi=0, color=[0, 0.7, 0.9, 1], size=0.09, name='Robot', show_trail=True)
the_map.addObject(robot)
the_map.addObject(Circle('pillar', x=1, y=0.5, radius=0.2, color=[0.8, 0.4, 0.2, 0.5]))
page.add(map_widget, row=1, column=1, width=30, height=18)
robot.update({'x': 0.4, 'y': 0.1, 'psi': 0.3})                       # in your loop
the_map.events.double_click.on(lambda data, *args, **kwargs: go_to(data['x'], data['y']))''',
    'BabylonWidget': '''from bilbolab_gui.scene3d import (BabylonWidget, BabylonVisualization, BabylonCamera, CheckeredFloor, Box,
                                  Cylinder, BabylonBilbo, PathDrawing)

scene = BabylonVisualization(id='arena')
scene_widget = BabylonWidget(widget_id='scene', babylon=scene)   # also starts the scene
page.add(scene_widget, row=1, column=1, width=36, height=18)

scene.addObject(CheckeredFloor('floor', tile_size=0.5, tiles_x=6, tiles_y=4))   # 3 x 2 m around (0, 0)
wall = Box('wall_n', color=[0.33, 0.36, 0.42], size={'x': 3.1, 'y': 0.05, 'z': 0.22})
wall.setPosition(x=0, y=1.0, z=0.11)
scene.addObject(wall)
pillar = Cylinder('pillar', color=[0.78, 0.42, 0.25], diameter=0.3, height=0.3)
pillar.setPosition(x=0, y=0, z=0.15)
scene.addObject(pillar)
robot = BabylonBilbo('robot', text='1', color=[0.0, 0.7, 0.9])
scene.addObject(robot)
trail = PathDrawing('trail', pathColor=[0.0, 0.7, 0.9, 0.9], pathWidth=0.02)
scene.addObject(trail)

robot.set_state(x=0.55, y=0.0, theta=0.1, psi=1.57)   # position, pitch and heading
trail.setPoints([[0.55, -0.3], [0.55, 0.0]])             # a line on the floor

# The camera, from Python
scene.animate_camera(BabylonCamera(target=[0, 0, 0], alpha=-1.1, beta=0.9, radius=2.7), duration=2.0)
scene.center_camera_on(robot)                            # follow it; scene.stop_following() ends that
scene.set_label('mode', 'Following robot 1', x=0.03, y=0.06)   # text over the scene''',
    'Grid': '''from bilbolab_gui.layout import Grid

keys = Grid('keys', rows=2, columns=4)
for i in range(8):
    keys.add(Button(widget_id=f'key_{i}', text=str(i + 1)), row=1 + i // 4, column=1 + i % 4, width=1, height=1)
page.add(keys, row=1, column=1, width=12, height=4)''',
    'Stack': '''from bilbolab_gui.layout import Stack

side = Stack('side', direction='vertical', gap=6)
page.add(side, row=1, column=39, width=12, height=18)
side.add(status, size=150)       # fixed height in px
side.add(log, grow=1)            # takes the rest''',
    'Tabs': '''from bilbolab_gui.layout import Tabs

views = Tabs('views')
views.add(plot, title='Telemetry')
views.add(map_widget, title='Map')
page.add(views, row=1, column=1, width=30, height=18)
views.select(map_widget)''',
    'Collapsible': '''from bilbolab_gui.layout import Collapsible, Stack

side = Stack('side', direction='vertical', gap=6)
side.add(Collapsible('drive_box', title='Drive', child=drive_grid), size=220)
page.add(side, row=1, column=39, width=12, height=18)
side.children['drive_box'].collapse(True)''',
    'Widget_Group': '''from bilbolab_gui.widgets import Widget_Group

group = Widget_Group(group_id='indicators', rows=2, columns=4, title='Indicators', show_title=True,
                     border_color=[0.36, 0.61, 0.86])
group.addWidget(link, row=1, column=1, width=2, height=2)
page.add(group, row=1, column=1, width=16, height=5)''',
    'GroupPageWidget': '''from bilbolab_gui.widgets import GroupPageWidget, PagedWidgetGroup

tabs = GroupPageWidget(group_id='old_tabs')
for name in ('A', 'B'):
    tab = PagedWidgetGroup(group_id=f'tab_{name}', title=f'Tab {name}')
    tab.addWidget(Button(widget_id=f'b_{name}', text=name), row=1, column=1, width=4, height=2)
    tabs.addGroup(tab)
page.add(tabs, row=1, column=1, width=16, height=8)''',
}
