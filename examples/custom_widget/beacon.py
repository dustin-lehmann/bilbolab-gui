"""The Python half of the beacon, a 3D object. The JavaScript half is frontend/beacon.js."""
from bilbolab_gui.scene3d import BabylonObject


class Beacon(BabylonObject):
    """A pole with a light and a ring that pulses on the floor while the beacon is active."""
    type = 'example_beacon'             # the name the JavaScript class is registered under (registerBabylonObject)

    def __init__(self, object_id: str, x: float = 0, y: float = 0, color=(1.0, 0.8, 0.1), height: float = 0.4,
                 **kwargs):
        super().__init__(object_id, **kwargs)
        self.config.update({'color': list(color), 'height': height})
        self.x, self.y, self.active = x, y, True

    def set(self, x: float | None = None, y: float | None = None, active: bool | None = None):
        if x is not None:
            self.x = x
        if y is not None:
            self.y = y
        if active is not None:
            self.active = active
        self.update()                    # sends getData(); arrives in update(data) of the JavaScript class

    def getConfig(self) -> dict:
        """What the JavaScript class gets as this.config when it is built."""
        return {**self.config}

    def getData(self) -> dict:
        """What the JavaScript class gets as this.data when it is built, and in update(data) afterwards."""
        return {'x': self.x, 'y': self.y, 'active': self.active}
