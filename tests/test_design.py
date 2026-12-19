"""
Layout files: load one, reach the widgets by id, connect functions by name, bind, and generate the program.

    python tests/test_design.py
"""
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bilbolab_gui import GUI, design
from bilbolab_gui.widgets import Button, SliderWidget, StatusWidget
from bilbolab_gui.layout import Stack

LAYOUT = '''
gui: {id: robot, options: {bottom_group_size: [2, 4]}}
bottom_group:
  - {id: battery, type: BatteryIndicatorWidget, row: 1, column: 1, width: 2, height: 1, value: 0.8}
categories:
  - id: demo
    name: Demo
    icon: D
    headbar:
      - {id: fleet, type: TextWidget, row: 1, column: 15, width: 4, height: 1, text: Fleet}
    pages:
      - id: home
        grid_size: [10, 20]
        widgets:
          - {id: start, type: Button, row: 1, column: 1, width: 6, height: 3, text: Start}
          - {id: gain, type: SliderWidget, row: 4, column: 1, width: 12, height: 2, min_value: 0, max_value: 10,
             bind: controller.gain}
          - {id: speed, type: DigitalNumberWidget, row: 6, column: 1, width: 6, height: 2,
             bind: {target: robot.speed, direction: to_widget, rate: 50}}
          - {id: limiter, type: CheckboxWidget, row: 8, column: 1, width: 6, height: 1, value: true}
          - id: side
            type: Stack
            row: 1
            column: 13
            width: 8
            height: 10
            direction: vertical
            widgets:
              - {id: stop, type: Button, text: Stop, place: {size: 60}}
              - id: box
                type: Grid
                rows: 2
                columns: 2
                widgets:
                  - {id: drive, type: JoystickWidget, row: 1, column: 1, width: 2, height: 2}
          - id: state
            type: StatusWidget
            row: 9
            column: 1
            width: 6
            height: 2
            elements: {imu: {label: IMU, color: [0, 1, 0], status: OK}}
      - id: other
        widgets:
          - {id: start, type: Button, text: Start here too}
    categories:
      - id: sub
        pages: [{id: p}]
'''


class Controller:
    gain = 2


def check(condition, text):
    if not condition:
        raise AssertionError(text)


def expect_error(function, part):
    try:
        function()
    except (design.DesignError, AttributeError) as e:
        check(part in str(e), f"expected '{part}' in: {e}")
    else:
        raise AssertionError(f"expected an error with '{part}'")


folder = tempfile.mkdtemp()
path = os.path.join(folder, 'robot.gui.yaml')
with open(path, 'w') as file:
    file.write(LAYOUT)

# --- loading and access by id -----------------------------------------------------------------------------------------
gui = GUI.load(path, host='localhost', run_js=False)
ui = gui.ui
check(gui.id.strip(':') == 'robot' and ui.demo.home().grid_size == (10, 20), 'gui and page options')
check(isinstance(ui.gain, SliderWidget) and ui.gain is ui.demo.home.gain is ui['demo/home/gain'], 'access by id')
check(isinstance(ui.demo.home.side, Stack) and ui.stop.parent is ui.side, 'nested nodes')
check(ui.stop.parent_config['size'] == 60 and ui.drive.parent_config['width'] == 2, 'placement')
check(isinstance(ui.state, StatusWidget) and ui.battery.parent is gui.bottom_group, 'status elements, bottom group')
check(ui.fleet.parent is ui.demo().headbar and 'p' in dir(ui.demo.sub), 'headbar, nested category')
check(isinstance(ui.demo.home.start, Button) and ui.demo.other.start.config['text'] == 'Start here too', 'pages')
expect_error(lambda: ui.start, 'several widgets')
expect_error(lambda: ui.gian, "did you mean 'gain'")

# --- handlers by name and bindings ------------------------------------------------------------------------------------
calls = []
controller = Controller()
robot = {'speed': 1.5}


def on_home_start_click():
    calls.append('start')


def on_stop_click(button, **kwargs):
    calls.append(button.id)


def on_gain_value_changed(value):
    calls.append(('gain', value))


def on_drive_position_changed(x, y):
    calls.append((x, y))


def on_limiter_changed(*args, **kwargs):
    calls.append(args)


connected = design.connect(gui, dict(globals()))
check(len(connected) == 5, f'connected {connected}')
check(design.connect(gui, dict(globals())) == [], 'connecting twice registers nothing twice')
time.sleep(0.3)
calls.clear()  # the bindings showed their first values, which the sliders report as changes
ui.demo.home.start.handleEvent({'event': 'click'})
ui.stop.handleEvent({'event': 'click'})
ui.gain.callbacks.value_changed.call(7)
ui.drive.callbacks.position_changed.call(0.5, -1)
ui.limiter.callbacks.changed.call(False)
check(calls == ['start', 'stop', ('gain', 7), (0.5, -1), (False,)], f'handlers: {calls}')
check(controller.gain == 7, 'binding to the target')
controller.gain = 4
robot['speed'] = 2.5
time.sleep(0.4)
check(ui.gain.value == 4 and ui.speed.value == 2.5, f'binding to the widget: {ui.gain.value}, {ui.speed.value}')

expect_error(lambda: design.connect(gui, {'on_start_click': lambda: None}), 'several widgets')
expect_error(lambda: GUI.load(path, context={}, host='localhost', run_js=False), "no 'controller'")
for text, part in (('categories: [{id: a, pages: [{id: p, widgets: [{id: x, type: Buton}]}]}]', "mean 'Button'"),
                   ('categories: [{id: a, pages: [{id: p, widgets: [{id: x, type: Button, row: 99, column: 1}]}]}]',
                    'a/p/x')):
    bad = os.path.join(folder, 'bad.gui.yaml')
    with open(bad, 'w') as file:
        file.write(text)
    expect_error(lambda: GUI.load(bad, host='localhost', run_js=False), part)

# --- a GUI built in code has the same access --------------------------------------------------------------------------
check(design.Design.read(path).data['gui']['id'] == 'robot', 'reading')
copy = os.path.join(folder, 'copy.gui.yaml')
design.Design.read(path).write(copy)
check(GUI.load(copy, host='localhost', run_js=False).ui.drive.id == 'drive', 'write and load again')

# --- generating the program -------------------------------------------------------------------------------------------
result = design.generate(path)
check(result['created'] and 'on_home_start_click' in result['added'] and 'on_other_start_click' in result['added']
      and 'on_gain_value_changed' in result['added'] and 'on_speed_click' not in result['added'], str(result))
script = result['script']
with open(script) as file:
    source = file.read()
source = source.replace('def on_stop_click():\n    # Button \'stop\' (demo/home/side): click\n    pass',
                        'def on_stop_click():\n    print("MINE")')
check('MINE' in source, 'the generated function is where it is expected')
source = source.replace('def on_gain_value_changed(value)', 'def on_home_gain_value_changed(value)')
with open(script, 'w') as file:
    file.write(source + '\ncontroller = None\n')
check(design.generate(path)['added'] == [], 'nothing to add; a function under its longer name counts')

with open(path, 'a') as file:
    file.write('  - id: extra\n    pages:\n      - id: page\n        widgets:\n'
               '          - {id: go, type: Button}\n          - {id: old, type: Button}\n')
result = design.generate(path)
check(result['added'] == ['on_go_click', 'on_old_click'], str(result))
with open(script) as file:
    source = file.read()
check('MINE' in source and source.index('def on_go_click') < source.index(design.START_MARKER), 'appended in place')
compile(source, script, 'exec')
with open(result['ui']) as file:
    check('go: Button' in file.read(), 'the typed module lists the new widget')
with open(path) as file:
    text = file.read()
with open(path, 'w') as file:
    file.write(text.replace('          - {id: old, type: Button}\n', ''))
check(design.generate(path)['unused'] == ['on_old_click'], 'a function whose widget is gone is reported')

# the generated program imports and connects (bindings need the objects the layout names)
code = ("import robot, robot_ui, bilbolab_gui.design as d\n"
        "class C: gain = 1\n"
        "robot.controller = C(); robot.robot = {'speed': 0}\n"
        "print(sorted(d.connect(robot_ui.gui, vars(robot))))")
env = {**os.environ, 'PYTHONPATH': os.path.join(os.path.dirname(__file__), '..')}
run = subprocess.run([sys.executable, '-c', code], cwd=folder, capture_output=True, text=True, env=env, timeout=60)
check('on_go_click' in run.stdout and 'on_stop_click' in run.stdout, run.stdout + run.stderr)

# --- the editor: what the browser sends is applied to the layout and to the GUI ---------------------------------------
from bilbolab_gui.designer import Editor, catalog

types = {entry['type']: entry for entry in catalog()}
check(len(types) > 30 and types['Stack']['container'] == 'node' and types['Grid']['container'] == 'grid', 'catalog')
check(any(option['name'] == 'text' and option['description'] for option in types['Button']['options']), 'option texts')

new_layout = os.path.join(folder, 'edited.gui.yaml')
editor = Editor(new_layout, host='localhost', run_js=False)      # the file does not exist yet: one empty page
states = []
editor.gui.function = lambda name, state, **kwargs: states.append(state)
HOME = ['categories', 0, 'pages', 0]


def act(**message):
    editor.handle(message)
    return states[-1]


state = act(action='add_widget', pointer=HOME, type='Button')
check(state['select'] == HOME + ['widgets', 0] and state['dirty'] and state['can_undo'], 'adding a widget')
act(action='add_widget', pointer=HOME, type='SliderWidget')
check(act(action='move', pointer=HOME + ['widgets', 0], column=4)['error'], 'a move onto another widget is refused')
check(editor.gui.ui.button1.parent_config['column'] == 1, 'and the GUI is as before')
act(action='move', pointer=HOME + ['widgets', 0], row=10, column=20, width=8, height=4)
act(action='set', pointer=HOME + ['widgets', 0], key='text', value='Go')
act(action='set', pointer=HOME + ['widgets', 0], key='color', value='[0.1, 0.5, 0.2]')
act(action='set', pointer=HOME + ['widgets', 0], key='id', value='go')
check('id' in act(action='set', pointer=HOME + ['widgets', 0], key='id', value='slider1')['error'], 'ids stay unique')
go = editor.gui.ui.go
check(go.config['text'] == 'Go' and go.config['color'] == [0.1, 0.5, 0.2] and go.parent_config['row'] == 10, 'options')
check(state['handlers'] is not None and 'on_go_click' in states[-1]['handlers']['main/home/go'], 'function names')
act(action='add_widget', pointer=HOME, type='Stack')
act(action='add_widget', pointer=HOME + ['widgets', 2], type='Button')
act(action='set', pointer=HOME + ['widgets', 2, 'widgets', 0], key='place.size', value='60')
check(editor.gui.ui.button1.parent is editor.gui.ui.stack1 and editor.gui.ui.button1.parent_config['size'] == 60,
      'a widget inside a layout node')
act(action='duplicate', pointer=HOME + ['widgets', 2])
check(editor.gui.ui.button2.parent is editor.gui.ui.stack2, 'duplicating renames the children too')
state = act(action='add_category', pointer=[], id='robots')
check(state['select'] == ['categories', 1, 'pages', 0] and len(state['pages']) == 2, 'a new category has a page')
act(action='add_page', pointer=['categories', 0])
check(act(action='delete', pointer=['categories', 1, 'pages', 0])['error'], 'the last page of a category stays')
act(action='set', pointer=HOME, key='grid_size', value='[20, 60]')
check(editor.gui.ui.main.home().grid_size == (20, 60) and editor.gui.ui.go.id == 'go', 'page options rebuild the page')
act(action='delete', pointer=HOME + ['widgets', 1])
expect_error(lambda: editor.gui.ui.slider1, 'No widget')
act(action='undo')
check(editor.gui.ui.slider1.id == 'slider1' and states[-1]['can_redo'], 'undo')
# the fixed areas: the bottom area of the GUI, and the top bar and bottom area of a category
MAIN = ['categories', 0]
state = act(action='add_widget', pointer=[], area='bottom_group', type='BatteryIndicatorWidget')
check(state['select'] == ['bottom_group', 0] and state['areas']['bottom'] == [3, 3], 'the bottom area of the GUI')
check(editor.gui.ui.battery_indicator1.parent is editor.gui.bottom_group, 'the widget is in it')
act(action='add_widget', pointer=MAIN, area='headbar', type='TextWidget', row=1, column=15, width=4, height=1)
check(editor.gui.ui.text1.parent is editor.gui.ui.main().headbar, 'the top bar of a category')
check('size first' in act(action='add_widget', pointer=MAIN, area='bottom_group', type='Button')['error'],
      'a category has no bottom area until it gets a size')
state = act(action='set_area', pointer=MAIN, area='bottom_group', rows=2, columns=4)
check(state['reload'] and editor.gui.options['category_bottom_group_size'] == [2, 4], 'switching it on')
check(not act(action='add_widget', pointer=MAIN, area='bottom_group', type='Button')['reload'], 'reload is said once')
stop = editor.gui.ui.main().bottom_group.objects['button3']
check(stop.parent_config == {'row': 1, 'column': 1, 'width': 1, 'height': 1}, 'a widget in the category area')
act(action='move', pointer=MAIN + ['bottom_group', 0], width=4, height=2)
check('main/bottom/button3' in states[-1]['handlers'], 'function names for widgets in an area')
state = act(action='set_area', pointer=[], area='bottom_group', rows=2, columns=6)
check(state['reload'] and editor.gui.bottom_group.config['columns'] == 6
      and editor.gui.ui.battery_indicator1.parent is editor.gui.bottom_group, 'resizing the bottom area of the GUI')
check(act(action='set_area', pointer=MAIN, area='bottom_group', rows=1, columns=2)['error'], 'too small is refused')
check(editor.gui.ui.main().bottom_group.config['columns'] == 4, 'and the area is as before')

note = act(action='save')['note']
check('edited.py' in note and not states[-1]['dirty'], note)
with open(os.path.join(folder, 'edited.py')) as file:
    check('def on_go_click():' in file.read(), 'saving writes the program')
check(GUI.load(new_layout, host='localhost', run_js=False).ui.go.config['text'] == 'Go', 'the saved layout loads')
for _ in range(40):
    act(action='undo')
check(editor.gui.bottom_group.config['columns'] == 3 and editor.gui.ui.main().bottom_group is None,
      'undo takes the areas back')
check(editor.design.data['categories'][0]['pages'][0]['widgets'] == [] and len(editor.gui.categories) == 1,
      'undo back to the start')

print('design: ok')
os._exit(0)
