from pydantic import BaseModel, Field, PrivateAttr
from .drone_factory import Drone
from .hub import Hub


class Connection(BaseModel):
    """A Connection class contains a reference to two hubs that it connects and
    a capacity of drones that can simultaniously move on a connection.
    Initializing of an object is done through pydantic BaseModel validation.
    Hubs can be passed as either strings or objects. If strings, they should
    be later replaced with appropriate Hub instances for the full
    functionality of a Connection."""
    hub1: Hub | str
    hub2: Hub | str
    max_link_capacity: int = Field(ge=1, default=1)
    _occupied: int = PrivateAttr(default=0)
    _middle_coor: tuple[float, float] = PrivateAttr(default=(0, 0))
    _drones_present: list[Drone] = PrivateAttr(default=[])

    def get_hub1(self) -> Hub:
        """Returns hub1 object. Raises AssertionError if hub1 is a string."""
        assert isinstance(self.hub1, Hub), \
            f"Hub {self.hub1} has incompatible type str"
        return self.hub1

    def get_hub2(self) -> Hub:
        """Returns hub2 object. Raises AssertionError if hub2 is a string."""
        assert isinstance(self.hub2, Hub), \
            f"Hub {self.hub2} has incompatible type str"
        return self.hub2

    def get_position(self) -> tuple[float, float]:
        """Returns connection middle (x, y) coordinates."""
        return self._middle_coor

    def occupy(self, n: int) -> None:
        """Increases occupancy of the connection for *n* drones."""
        self._occupied += n

    def get_capacity(self) -> int:
        """Retuns a number of drones that a connection can accept."""
        return self.max_link_capacity - self._occupied
