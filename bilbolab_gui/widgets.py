"""Every widget in one place."""
# buttons
from bilbolab_gui.lib.objects.python.buttons import Button, MultiStateButton, ConfirmButton
# inputs
from bilbolab_gui.lib.objects.python.sliders import SliderWidget, ClassicSliderWidget
from bilbolab_gui.lib.objects.python.dial import RotaryDialWidget
from bilbolab_gui.lib.objects.python.select import MultiSelectWidget
from bilbolab_gui.lib.objects.python.checkbox import CheckboxWidget
from bilbolab_gui.lib.objects.python.text_input import InputWidget
from bilbolab_gui.lib.objects.python.joystick import JoystickWidget
from bilbolab_gui.lib.objects.python.color_picker import ColorPickerWidget
# displays
from bilbolab_gui.lib.objects.python.number import DigitalNumberWidget, DigitalClockWidget, SparklineNumber
from bilbolab_gui.lib.objects.python.text import TextWidget, StatusWidget, StatusWidgetElement, LineScrollWidget
from bilbolab_gui.lib.objects.python.indicators import (CircleIndicator, LoadingIndicator, ProgressIndicator,
                                                        BatteryIndicatorWidget, ConnectionIndicator,
                                                        InternetIndicator, NetworkIndicator, JoystickIndicator)
from bilbolab_gui.lib.objects.python.image import ImageWidget, UpdatableImageWidget
# tables
from bilbolab_gui.lib.objects.python.table import (Table, TableGroup, TextColumn, NumberColumn, SliderColumn,
                                                   CheckboxColumn, IndicatorColumn, SelectColumn, ButtonColumn)
from bilbolab_gui.lib.objects.python.parameters import ParameterTable
# feedback
from bilbolab_gui.lib.objects.python.callout import Callout, CalloutType
from bilbolab_gui.lib.objects.python.popup import Popup
from bilbolab_gui.lib.objects.python.log_viewer import LogViewer
from bilbolab_gui.lib.objects.python.timeline import Timeline
from bilbolab_gui.lib.objects.python.state_machine import StateMachineWidget
# experiments
from bilbolab_gui.lib.objects.python.experiment_designer import ExperimentDesignerWidget
from bilbolab_gui.lib.objects.python.experiment_viewer import ExperimentViewerWidget
# groups, and the base classes for your own widgets
from bilbolab_gui.lib.objects.objects import (Widget, Widget_Group, PagedWidgetGroup, GroupPageWidget,
                                              ContextMenuItem, ContextMenuGroup)
from bilbolab_gui.lib.objects.objects import Widget_Callbacks
from bilbolab_gui.lib.objects.config import WidgetConfig
from bilbolab_gui.utils.callbacks import callback_definition, CallbackContainer
# plots, map and 3D have their own modules as well
from bilbolab_gui.lib.plot.realtime.rt_plot import RT_Plot_Widget
from bilbolab_gui.lib.plot.realtime.scope import ScopeWidget, ScopeSource
from bilbolab_gui.lib.plot.lineplot.lineplot_widget import LinePlotWidget
from bilbolab_gui.lib.map.map import MapWidget
from bilbolab_gui.lib.objects.python.babylon_widget import BabylonWidget

__all__ = [name for name in dir() if not name.startswith('_')]
