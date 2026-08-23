from pydantic import BaseModel, Field, PrivateAttr, model_validator
from enum import Enum
from .drone_factory import Drone
from typing import Any
from typing_extensions import Self


class Zone(str, Enum):
    normal = 'normal'
    blocked = 'blocked'
    restricted = 'restricted'
    priority = 'priority'


class Hub(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    x: int
    y: int
    color: str = Field(min_length=1, default='')
    zone: Zone = Zone.normal
    max_drones: int = Field(ge=1, default=1)
    _occupied: int = PrivateAttr(default=0)
    _neighbours: list[Any] = PrivateAttr(default=[])
    _drones_present: list[Drone] = PrivateAttr(default=[])

    @model_validator(mode='after')
    def validate_hub_rules(self) -> Self:
        if "-" in self.name:
            raise ValueError("Name cannot contain hyphens ('-')")
        return self

    def set_position(self, x: int, y: int) -> None:
        """Sets Hub's (x, y) position."""
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int, int]:
        """Returns Hub's (x, y) position."""
        return (self.x, self.y)

    def occupy(self, n: int) -> None:
        self._occupied += n

    def get_capacity(self) -> int:
        return self.max_drones - self._occupied
