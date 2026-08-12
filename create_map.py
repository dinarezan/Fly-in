from pydantic import BaseModel, Field, model_validator, ValidationError
from typing_extensions import Self
from typing import Any
from enum import Enum
from read_from_file import read_map

class Zone(str, Enum):
    normal = 'normal'
    blocked = 'blocked'
    restricted = 'restricted'
    priority = 'priority'


class Hub(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    color: str = ''
    zone: Zone = Zone.normal
    max_drones: int = 1


class Connection(BaseModel):
    hub1: Hub | str
    hub2: Hub | str
    max_link_capacity: int = 1

    @model_validator(mode='before')
    @classmethod
    def connection_split(cls, data: str) -> str:
        if isinstance(data, str):
            connection = data.split('-')
            if len(connection) != 2:
                raise ValueError("Connection must contain 2 hubs")
            return {"hub1": connection[0], "hub2": connection[1]}
        return data


class Map(BaseModel):
    nb_drones: int = Field(ge=1)
    start_hub: Hub
    end_hub: Hub
    hubs: list[Hub]
    connections: list[Connection]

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


def create_map(file: str) -> dict[str, Any] | None:
    """
    Reads from a file given as an argument and returns fully validated
    dictionary of drone network parameters.\n
    On error returns None.
    """
    try:
        data = read_map(file)
        configuration = Map(**data).model_dump()
        return configuration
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
