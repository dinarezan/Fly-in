from pydantic import BaseModel, Field, model_validator, ValidationError, PrivateAttr
from typing_extensions import Self
from typing import Any
from enum import Enum
from read_from_file import read_map
from drone_factory import Drone, DroneFactory
from basic_inheritance import Flyin
import copy

class Zone(str, Enum):
    normal = 'normal'
    blocked = 'blocked'
    restricted = 'restricted'
    priority = 'priority'


class Hub(BaseModel, Flyin):
    name: str = Field(min_length=1, max_length=20)
    x: int
    y: int
    color: str = Field(min_length=1, default='')
    zone: Zone = Zone.normal
    max_drones: int = Field(ge=1, default=1)
    occupied: int = PrivateAttr(default=0)

    @model_validator(mode='after')
    def validate_hub_rules(self) -> Self:
        if "-" in self.name:
            raise ValueError("Name cannot contain hyphens ('-')")
        return self

    @model_validator(mode='after')
    def set_neighbours(self) -> Self:
        self.neighbours: list[Hub] = []

    def get_hub_capacity(self) -> int:
            return self.max_drones - self.occupied


class Connection(BaseModel):
    hub1: Hub | str
    hub2: Hub | str
    max_link_capacity: int = Field(ge=1, default=1)
    occupied: int = PrivateAttr(default=0)

    def occupy(self) -> None:
        self.occupied += 1

    def get_conn_capacity(self) -> int:
        return self.max_link_capacity - self.occupied


class Map(BaseModel):
    nb_drones: int = Field(ge=1)
    start_hub: Hub
    end_hub: Hub
    hubs: list[Hub] = []
    connections: list[Connection] = []
    _drones: list[Drone] = PrivateAttr(default_factory=list)

    @model_validator(mode='after')
    def validate_hub_duplicates(self) -> Self:
        hub_names = [hub.name for hub in self.hubs]
        hub_names.append(self.start_hub.name)
        hub_names.append(self.end_hub.name)
        hub_coors = [(hub.x, hub.y) for hub in self.hubs]
        hub_coors.append((self.start_hub.x, self.start_hub.y))
        hub_coors.append((self.end_hub.x, self.end_hub.y))
        while hub_names:
            name = hub_names.pop()
            if name in hub_names:
                raise ValueError(f"Hub duplicate name found ({name})")
        while hub_coors:
            coor = hub_coors.pop()
            if coor in hub_coors:
                raise ValueError(f"Hub duplicate coordinates found {coor}")
        return self

    @model_validator(mode='after')
    def validate_connection_duplicates(self) -> Self:
        sets = []
        for conn in self.connections:
            if conn.hub1 == conn.hub2:
                raise ValueError("Invalid connection: Hub cannot be connected with itself.")
            s = set([conn.hub1, conn.hub2])
            sets.append(s)
        while sets:
            s = sets.pop()
            if s in sets:
                raise ValueError(f"Connection duplicate caught: {s}")
        return self

    @model_validator(mode='after')
    def validate_connection_hubs(self) -> Self:
        hub_map = {hub.name: hub for hub in self.hubs}
        hub_map[self.start_hub.name] = self.start_hub
        hub_map[self.end_hub.name] = self.end_hub
        for conn in self.connections:
            if isinstance(conn.hub1, str):
                if conn.hub1 not in hub_map.keys():
                    raise ValueError(f"Hub '{conn.hub1}' in connection doesn't exist.")
                conn.hub1 = hub_map[conn.hub1]
            if isinstance(conn.hub2, str):
                if conn.hub2 not in hub_map.keys():
                    raise ValueError(f"Hub '{conn.hub2}' in connection doesn't exist.")
                conn.hub2 = hub_map[conn.hub2]
        return self

    @model_validator(mode='after')
    def _initialize_drones(self) -> Self:
        self._drones = DroneFactory.create_drones(self.nb_drones, self.start_hub.x, self.start_hub.y, self.start_hub.name)
        return self

    @model_validator(mode='after')
    def max_drones_hubs(self) -> Self:
        self.end_hub.max_drones = self.nb_drones
        self.start_hub.max_drones = self.nb_drones
        return self

    @model_validator(mode='after')
    def find_neighbours(self) -> Self:
        for hub in (self.hubs + [self.start_hub, self.end_hub]):
            for conn in self.connections:
                if conn.hub1.name == hub.name:
                    hub.neighbours.append(conn.hub2)
                elif conn.hub2.name == hub.name:
                    hub.neighbours.append(conn.hub1)
                else:
                    continue

    def copy_all_hubs(self) -> list[Hub]:
        all_hubs = self.hubs + [self.start_hub, self.end_hub]
        return copy.deepcopy(all_hubs)

    def copy_all_drones(self) -> list[Drone]:
        return copy.deepcopy(self._drones)

    def bfs_max_flow(self) -> list[Hub]:
        visited = []
        visited.append([self.start_hub])
        path = []
        while visited:
            path = visited.pop(0)
            current = path[-1]
            if current.name == self.end_hub.name:
                return path
            for neighbour in current.neighbours:
                new_path = list(path)
                new_path.append(neighbour)
                visited.append(new_path)


def create_map(file: str) -> Map | None:
    """
    Reads from a file given as an argument and returns fully validated
    dictionary of drone network parameters.\n
    On error returns None.
    """
    try:
        data = read_map(file)
        map = Map(**data)
        return map
    except ValidationError as e:
        error_count = e.error_count()
        plural = "error" if error_count == 1 else "errors"
        print(f"{error_count} validation {plural} for Map")
        for error in e.errors():
            field_name = " -> ".join(str(loc) for loc in error['loc'])
            raw_msg = str(error['msg'])
            if not field_name:
                print(raw_msg.removeprefix("Value error, "))
            else:
                print(f"{field_name}: {raw_msg}")
        return None
    except Exception as e:
        print(e)
        return None


if __name__ == "__main__":
    print(create_map('maps/easy/03_basic_capacity.txt'))
