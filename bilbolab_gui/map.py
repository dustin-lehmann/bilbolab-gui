"""The 2D map and the objects that can be put on it."""
from bilbolab_gui.lib.map.map import MapWidget
from bilbolab_gui.lib.map.map_objects import (Point, Line, Circle, Ellipse, Rectangle, Agent, VisionAgent,
                                              CoordinateSystem, MapObjectGroup)

__all__ = ['MapWidget', 'Point', 'Line', 'Circle', 'Ellipse', 'Rectangle', 'Agent', 'VisionAgent',
           'CoordinateSystem', 'MapObjectGroup']
