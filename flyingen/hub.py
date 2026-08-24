from pydantic import BaseModel, Field, PrivateAttr, model_validator
from enum import Enum
from .drone_factory import Drone
from typing import Any
from typing_extensions import Self


class Zone(str, Enum):
    """string Enumeration of 4 Zone types: normal, blocked,
    restricted and priority."""
    normal = 'normal'
    blocked = 'blocked'
    restricted = 'restricted'
    priority = 'priority'


class Hub(BaseModel):
    """Hub class containing its name, x, y, color, zone and max_drone
    limitation. Initialized with pydantic BaseModel validation. Raises
    ValueError if any of the arguments passed don't satisfy after validation.
    """
    name: str = Field(min_length=1, max_length=20)
    x: int
    y: int
    color: str = Field(min_length=1, default='')
    zone: Zone = Zone.normal
    max_drones: int = Field(ge=1, default=1)
    _occupied: int = PrivateAttr(default=0)
    _reserved: int = PrivateAttr(default=0)
    _neighbours: list[Any] = PrivateAttr(default=[])
    _drones_present: list[Drone] = PrivateAttr(default=[])

    @model_validator(mode='after')
    def validate_hub_rules(self) -> Self:
        """'after' model validator raises ValueError if a hub name contains
        hypens '-'."""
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
        """Increases hub's occupation for *n*."""
        self._occupied += n

    def reserve(self, n: int) -> None:
        self._reserved += n

    def get_capacity(self) -> int:
        """Returns number of drones that a hub can accept."""
        return self.max_drones - self._occupied - self._reserved
