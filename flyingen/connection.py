from pydantic import BaseModel, Field, PrivateAttr
from .drone_factory import Drone
from .hub import Hub


class Connection(BaseModel):
    hub1: Hub | str
    hub2: Hub | str
    max_link_capacity: int = Field(ge=1, default=1)
    _occupied: int = PrivateAttr(default=0)
    _middle_coor: tuple[float, float] = PrivateAttr(default=(0, 0))
    _drones_present: list[Drone] = PrivateAttr(default=[])

    def get_hub1(self) -> Hub:
        assert isinstance(self.hub1, Hub), \
            f"Hub {self.hub1} has incompatible type str"
        return self.hub1

    def get_hub2(self) -> Hub:
        assert isinstance(self.hub2, Hub), \
            f"Hub {self.hub2} has incompatible type str"
        return self.hub2

    def get_position(self) -> tuple[float, float]:
        return self._middle_coor

    def occupy(self, n: int) -> None:
        self._occupied += n

    def get_capacity(self) -> int:
        return self.max_link_capacity - self._occupied
