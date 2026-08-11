from pydantic import BaseModel, Field, model_validator
from typing_extensions import Self


class HubValidator(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    x: int = Field(ge=0)
    y: int = Field(ge=0)


class ConnectionValidator(BaseModel):
    hub1: HubValidator | str
    hub2: HubValidator | str
    max_link_capacity: int = Field(default=1)

    @model_validator(mode='before')
    @classmethod
    def connection_split(cls, data: str) -> str:
        if isinstance(data, str):
            connection = data.split('-')
            if len(connection) != 2:
                raise ValueError("Connection must contain 2 hubs")
            return {"hub1": connection[0], "hub2": connection[1]}
        return data


class Validator(BaseModel):
    nb_drones: int = Field(ge=1)
    start_hub: HubValidator
    end_hub: HubValidator
    hubs: list[HubValidator]
    connections: list[ConnectionValidator]

    @model_validator(mode='after')
    def validate_connection_hubs(self) -> Self:
        hub_map = {hub.name: hub for hub in self.hubs}
        for conn in self.connections:
            if isinstance(conn.hub1, str):
                if conn.hub1 not in hub_map:
                    raise ValueError(f"Hub '{conn.hub1}' in connection doesn't exist.")
                conn.hub1 = hub_map[conn.hub1]
            if isinstance(conn.hub1, str):
                if conn.hub2 not in hub_map:
                    raise ValueError(f"Hub '{conn.hub2}' in connection doesn't exist.")
                conn.hub2 = hub_map[conn.hub2]
        return self


