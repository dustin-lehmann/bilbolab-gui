"""
Experiment Designer Example
===========================

The experiment designer is a node editor for experiments: actions (flow, timing, events, variables and the
actions of your robot or setup) connected into a sequence, saved and played as YAML.

  Page 1 - Designer:
    - the built-in actions and templates of bilbolab-gui
    - the actions of an example robot ("Demo Rover", actions/demo_rover.json)
    - the example's own templates (templates/<category>/<name>.yaml); "Save Template" writes there
    - Play prints the experiment YAML that on_play receives

  Page 2 - Viewer:
    - an experiment result (generated here) shown with the experiment viewer, with plot presets

The program decides what the designer offers. An action library is a JSON file (or a dict) like
actions/demo_rover.json: categories, actions with their parameters and ports, requirements, guards.

Run from the root of the repository:
    python -m examples.experiment_designer.experiment_designer_example
"""

import math
import os
import time

from bilbolab_gui.utils.network.network import getHostIP
from bilbolab_gui.gui import GUI, Category, Page
from bilbolab_gui.widgets import ExperimentDesignerWidget, ExperimentViewerWidget

HERE = os.path.dirname(os.path.abspath(__file__))

PRESETS = [
    {'label': 'Position', 'category': 'State', 'fields': ['state.x', 'state.y']},
    {'label': 'Speed', 'category': 'State', 'fields': ['state.v', 'input.forward']},
]


def on_play(yaml, file_path, **_):
    print(f"Play (file: {file_path})\n{yaml}")


def on_stop(**_):
    print("Stop")


def example_result() -> dict:
    """A made-up experiment result in the format the viewer reads."""
    samples = []
    for k in range(600):
        t = k * 0.02
        forward = 0.2 if 1 < t < 5 else (-0.2 if 7 < t < 11 else 0.0)
        samples.append({'time': t, 'tick': k,
                        'state': {'x': 0.2 * math.sin(0.3 * t), 'y': 0.05 * t, 'v': forward * (1 - math.exp(-t))},
                        'input': {'forward': forward}})
    return {
        'id': 'out_and_back', 'status': 'finished',
        'meta': {'description': 'Drive forward, pause, drive back', 'date': time.strftime('%Y-%m-%d %H:%M'),
                 'robot_id': 'rover1'},
        'samples': samples,
        'action_data': {
            'forward': {'type': 'drive', 'status': 'finished', 'start_tick': 50, 'end_tick': 250},
            'back': {'type': 'drive', 'status': 'finished', 'start_tick': 350, 'end_tick': 550},
        },
        'logs': [{'time': 0.0, 'level': 'info', 'message': 'Experiment started'}],
    }


def main():
    host = getHostIP()
    app = GUI(id='gui', host=host, run_js=True)

    category = Category(id='experiments', name='Experiments', icon='E')
    app.addCategory(category)

    page_designer = Page(id='designer', name='Designer')
    category.addPage(page_designer, position=1)

    designer = ExperimentDesignerWidget(
        widget_id='designer',
        actions=os.path.join(HERE, 'actions', 'demo_rover.json'),
        templates=os.path.join(HERE, 'templates'),
        on_play=on_play,
        on_stop=on_stop,
    )
    page_designer.addWidget(designer, row=1, column=1, width=50, height=18)

    page_viewer = Page(id='viewer', name='Viewer')
    category.addPage(page_viewer, position=2)

    viewer = ExperimentViewerWidget('viewer', presets=PRESETS)
    page_viewer.addWidget(viewer, row=1, column=1, width=50, height=18)
    viewer.load_data(example_result(), file_name='out_and_back.json')

    app.start()

    while True:
        time.sleep(1)


if __name__ == '__main__':
    main()
