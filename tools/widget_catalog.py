"""
The list of widgets the reference documents, with how to build one of each for introspection and for the GIFs.

Each entry: (class path, category, factory). The factory makes a typical instance; it is used to read the options,
callbacks and events, and by tools/record_widgets.py to show the widget.
"""
from __future__ import annotations

import dataclasses
import os

CATEGORIES = ['Buttons', 'Inputs', 'Displays', 'Indicators', 'Tables', 'Feedback', 'Experiments', 'Plots', 'Map and 3D',
              'Layout', 'Groups']

# the example's action library and templates, used for the experiment designer
_EXAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'examples', 'experiment_designer')


def _settings():
    @dataclasses.dataclass
    class Settings:
        max_speed: float = dataclasses.field(default=0.7, metadata={'min': 0.2, 'max': 1.5, 'unit': 'm/s',
                                                                    'help': 'Top speed.'})
        gain: float = dataclasses.field(default=2.5, metadata={'min': 0, 'max': 10})
        mode: str = dataclasses.field(default='smooth', metadata={'choices': ['smooth', 'direct']})
        limiter: bool = True
    return Settings()


def entries():
    from bilbolab_gui import widgets as W, layout as L
    from bilbolab_gui.widgets import StatusWidgetElement
    G, R, B, A = [0.15, 0.45, 0.2], [0.5, 0.15, 0.15], [0.2, 0.35, 0.55], [0.5, 0.42, 0.1]
    return [
        # --- buttons -------------------------------------------------------------------------------------------------
        ('Button', 'Buttons', lambda: W.Button(widget_id='w', text='Start', color=G)),
        ('MultiStateButton', 'Buttons', lambda: W.MultiStateButton(id='w', states=['OFF', 'ON', 'AUTO'], title='Mode',
                                                                   color=[[0.3, 0.3, 0.33], G, B])),
        ('ConfirmButton', 'Buttons', lambda: W.ConfirmButton(widget_id='w', text='Reset', color=R)),
        # --- inputs --------------------------------------------------------------------------------------------------
        ('SliderWidget', 'Inputs', lambda: W.SliderWidget(widget_id='w', title='Speed', min_value=0, max_value=100,
                                                          increment=1, value=40, continuousUpdates=True)),
        ('ClassicSliderWidget', 'Inputs', lambda: W.ClassicSliderWidget(widget_id='w', title='Gain:', value=30,
                                                                        increment=5, title_position='left',
                                                                        valuePosition='right')),
        ('RotaryDialWidget', 'Inputs', lambda: W.RotaryDialWidget(widget_id='w', title='Heading', min_value=-90,
                                                                  max_value=90, increment=5, value=0,
                                                                  continuousUpdates=True, dialColor=[0.4, 0.7, 0.9],
                                                                  dialWidth=6)),
        ('MultiSelectWidget', 'Inputs', lambda: W.MultiSelectWidget(
            widget_id='w', title='Profile:', title_position='left', value='normal',
            options={'normal': {'label': 'Normal', 'color': [0.3, 0.3, 0.4]},
                     'sport': {'label': 'Sport', 'color': [0.6, 0.3, 0.1]},
                     'eco': {'label': 'Eco', 'color': [0.1, 0.5, 0.2]}})),
        ('CheckboxWidget', 'Inputs', lambda: W.CheckboxWidget(widget_id='w', title='Limiter:', title_position='left',
                                                              value=True)),
        ('InputWidget', 'Inputs', lambda: W.InputWidget(widget_id='w', title='Gain 0–10:', title_position='left',
                                                        datatype='float', value=2.5,
                                                        validator=lambda x: 0 <= x <= 10,
                                                        inputFieldWidth='80px', inputFieldPosition='right')),
        ('JoystickWidget', 'Inputs', lambda: W.JoystickWidget('w', title='Drive', show_values=True)),
        ('ColorPickerWidget', 'Inputs', lambda: W.ColorPickerWidget('w', value=[1.0, 0.5, 0.0], title='Colour',
                                                                    swatches=[[1, 0, 0], [0, 1, 0], [0, 0, 1]])),
        # --- displays ------------------------------------------------------------------------------------------------
        ('DigitalNumberWidget', 'Displays', lambda: W.DigitalNumberWidget(widget_id='w', title='Speed', value=0.42,
                                                                          min_value=0, max_value=99, increment=0.01,
                                                                          unit='m/s')),
        ('SparklineNumber', 'Displays', lambda: W.SparklineNumber(widget_id='w', title='Pitch', min_value=-30,
                                                                  max_value=30, increment=0.1, unit='deg',
                                                                  show_unused_digits=False)),
        ('DigitalClockWidget', 'Displays', lambda: W.DigitalClockWidget(widget_id='w', display_format='HH:mm:ss')),
        ('TextWidget', 'Displays', lambda: W.TextWidget(widget_id='w', text='Hello from Python', font_size=14)),
        ('StatusWidget', 'Displays', lambda: W.StatusWidget(widget_id='w', elements={
            'imu': StatusWidgetElement(label='IMU', color=[0.1, 0.7, 0.2], status='OK'),
            'link': StatusWidgetElement(label='Link', color=[0.1, 0.7, 0.2], status='5 GHz'),
            'tracking': StatusWidgetElement(label='Tracking', color=[0.8, 0.7, 0.1], status='Searching')})),
        ('LineScrollWidget', 'Displays', lambda: W.LineScrollWidget(widget_id='w', font_size=10,
                                                                    include_time_stamp=True)),
        ('ImageWidget', 'Displays', lambda: W.ImageWidget(widget_id='w', image='', fit='contain')),
        ('UpdatableImageWidget', 'Displays', lambda: W.UpdatableImageWidget(widget_id='w', fit='contain')),
        # --- indicators ----------------------------------------------------------------------------------------------
        ('CircleIndicator', 'Indicators', lambda: W.CircleIndicator(widget_id='w', color=[0.2, 0.85, 0.3], size=55)),
        ('LoadingIndicator', 'Indicators', lambda: W.LoadingIndicator(widget_id='w', color=[0.5, 0.7, 0.9],
                                                                      spinning=True)),
        ('ProgressIndicator', 'Indicators', lambda: W.ProgressIndicator(widget_id='w', value=0.4, title='Lap',
                                                                        label='40%', type='linear',
                                                                        direction='horizontal')),
        ('BatteryIndicatorWidget', 'Indicators', lambda: W.BatteryIndicatorWidget(widget_id='w', value=0.8,
                                                                                  voltage=16.2, show='percentage')),
        ('ConnectionIndicator', 'Indicators', lambda: W.ConnectionIndicator(widget_id='w')),
        ('InternetIndicator', 'Indicators', lambda: W.InternetIndicator(widget_id='w')),
        ('NetworkIndicator', 'Indicators', lambda: W.NetworkIndicator(widget_id='w')),
        ('JoystickIndicator', 'Indicators', lambda: W.JoystickIndicator(widget_id='w')),
        # --- tables --------------------------------------------------------------------------------------------------
        ('Table', 'Tables', lambda: W.Table(widget_id='w')),
        ('ParameterTable', 'Tables', lambda: W.ParameterTable('w', _settings(), title='Robot', show_title=True)),
        # --- feedback ------------------------------------------------------------------------------------------------
        ('LogViewer', 'Feedback', lambda: W.LogViewer('w', title='Log')),
        ('Timeline', 'Feedback', lambda: W.Timeline('w', title='Mission', window=60)),
        ('StateMachineWidget', 'Feedback', lambda: W.StateMachineWidget(
            'w', states={'idle': ('Idle', [0.5, 0.5, 0.5]), 'armed': ('Armed', [0.8, 0.65, 0.2]),
                         'running': ('Running', [0.2, 0.7, 0.35])},
            transitions=[('idle', 'armed'), ('armed', 'running'), ('running', 'idle'), ('armed', 'idle')])),
        # --- experiments ---------------------------------------------------------------------------------------------
        ('ExperimentDesignerWidget', 'Experiments', lambda: W.ExperimentDesignerWidget(
            'w', actions=os.path.join(_EXAMPLE, 'actions', 'demo_rover.json'),
            templates=os.path.join(_EXAMPLE, 'templates'))),
        ('ExperimentViewerWidget', 'Experiments', lambda: W.ExperimentViewerWidget('w')),
        # --- plots, map and 3D ---------------------------------------------------------------------------------------
        ('RT_Plot_Widget', 'Plots', lambda: W.RT_Plot_Widget(widget_id='w')),
        ('LinePlotWidget', 'Plots', lambda: W.LinePlotWidget(widget_id='w', title='Curve')),
        ('MapWidget', 'Map and 3D', lambda: W.MapWidget(widget_id='w', limits={'x': [-2, 2], 'y': [-1.5, 1.5]})),
        ('BabylonWidget', 'Map and 3D', lambda: W.BabylonWidget(widget_id='w')),
        # --- layout --------------------------------------------------------------------------------------------------
        ('Grid', 'Layout', lambda: L.Grid('w', rows=2, columns=2)),
        ('Stack', 'Layout', lambda: L.Stack('w', direction='vertical', gap=6)),
        ('Tabs', 'Layout', lambda: L.Tabs('w')),
        ('Collapsible', 'Layout', lambda: L.Collapsible('w', title='Drive')),
        # --- older groups --------------------------------------------------------------------------------------------
        ('Widget_Group', 'Groups', lambda: W.Widget_Group(group_id='w', rows=2, columns=4, title='Group',
                                                          show_title=True)),
        ('GroupPageWidget', 'Groups', lambda: W.GroupPageWidget(group_id='w')),
    ]
