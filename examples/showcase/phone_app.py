"""
The showcase on a phone or tablet: open http://<address>:8400/app next to the desktop page.

The same simulated robot as on the desktop, in the touch version of the GUI (`App`): a folder with the robot's
state and the mission buttons, a second page with a joystick, and the commands of the terminal as a list to tap.
"""

from bilbolab_gui import App, Folder, FolderPage
from bilbolab_gui.widgets import (Button, MultiStateButton, DigitalNumberWidget, SparklineNumber, JoystickWidget,
                                  TextWidget)

GREEN, RED, BLUE, AMBER, GREY = [0.15, 0.45, 0.2], [0.5, 0.15, 0.15], [0.2, 0.35, 0.55], [0.5, 0.42, 0.1], \
    [0.27, 0.28, 0.32]


class PhoneApp:

    def __init__(self, host, world, robot_pages, cli):
        self.world = world
        self.robot_pages = robot_pages
        self.app = App(app_id='showcase', host=host, run_js_app=False)  # the desktop GUI serves the page

        # --- Robot: state and mission ---------------------------------------------------------------------------------
        robot = Folder('robot', name='Robot', color=BLUE)
        self.app.addFolder(robot, row=1, column=1)

        self.mode = TextWidget(widget_id='mode', text='Idle', font_size=16)
        speed = DigitalNumberWidget(widget_id='speed', title='Speed', value=0, min_value=-9, max_value=9,
                                    increment=0.01, unit='m/s', show_unused_digits=False)
        goals = DigitalNumberWidget(widget_id='goals', title='Goals', value=0, min_value=0, max_value=999,
                                    increment=1, show_unused_digits=False)
        stop = Button(widget_id='stop', text='Stop', color=RED)
        home = Button(widget_id='home', text='Drive home', color=BLUE)
        self.patrol = MultiStateButton(id='patrol', states=['OFF', 'ON'], title='Patrol', color=[GREY, GREEN])
        shuffle = Button(widget_id='shuffle', text='Move obstacles', color=AMBER)
        robot.add(self.mode, row=1, column=1, width=2, height=1)
        robot.add(speed, row=1, column=3, width=2, height=1)
        robot.add(goals, row=1, column=5, width=2, height=1)
        robot.add(stop, row=2, column=1, width=2, height=1)
        robot.add(home, row=2, column=3, width=1, height=1)
        robot.add(self.patrol, row=2, column=4, width=1, height=1)
        robot.add(shuffle, row=2, column=5, width=2, height=1)

        speed.bind(world, 'v', direction='to_widget', rate=10, to_widget=lambda value: round(value, 2))
        goals.bind(world, 'goals_reached', direction='to_widget', rate=2)
        stop.callbacks.click.register(lambda *a, **kw: robot_pages.set_patrol(False) or world.stop())
        home.callbacks.click.register(lambda *a, **kw: world.go_home())
        self.patrol.callbacks.click.register(lambda *a, **kw: self.set_patrol(not world.patrol))
        shuffle.callbacks.click.register(lambda *a, **kw: world.shuffle_obstacles())

        # --- Robot, second page: drive by hand ------------------------------------------------------------------------
        drive = FolderPage('drive', name='Drive', rows=2, columns=6)
        robot.addPage(drive)
        stick = JoystickWidget('stick', title='Drive', show_values=True)
        pitch = SparklineNumber(widget_id='pitch', title='Pitch', min_value=-60, max_value=60, increment=0.1,
                                unit='deg', show_unused_digits=False)
        drive_speed = SparklineNumber(widget_id='drive_speed', title='Speed', min_value=-1.5, max_value=1.5,
                                      increment=0.01, unit='m/s', show_unused_digits=False)
        drive.add(stick, row=1, column=1, width=2, height=2)
        drive.add(drive_speed, row=1, column=3, width=2, height=1)
        drive.add(pitch, row=2, column=3, width=2, height=1)
        drive.add(TextWidget(widget_id='drive_hint', font_size=11,
                             text='Up and down: forward and back.\nLeft and right: turn.\n'
                                  'The desktop page shows the robot move.'), row=1, column=5, width=2, height=2)
        stick.callbacks.position_changed.register(lambda x, y, *a, **kw: world.drive_manual(float(y), float(x)))
        pitch.bind(world, 'pitch_deg', direction='to_widget', rate=10, to_widget=lambda value: round(value, 1))
        drive_speed.bind(world, 'v', direction='to_widget', rate=10, to_widget=lambda value: round(value, 2))

        # --- Commands: the same CLI as the desktop terminal, as a list to tap -----------------------------------------
        self.app.setCLI(cli)
        world.on_message.append(lambda text, level: self.app.print(f'[robot] {text}', color=(
            [0.95, 0.7, 0.3] if level in ('warning', 'rejected') else [0.6, 0.85, 0.65])))
        world.on_mode.append(self._on_mode)

    def set_patrol(self, on: bool):
        self.robot_pages.set_patrol(on)
        self.patrol.updateConfig(state='ON' if on else 'OFF')

    def _on_mode(self, mode: str):
        self.mode.updateConfig(text=mode.capitalize())
        if mode == 'manual':
            self.patrol.updateConfig(state='OFF')

    def start(self):
        self.app.start()
