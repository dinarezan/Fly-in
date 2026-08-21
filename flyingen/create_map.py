from pydantic import BaseModel, Field, model_validator, ValidationError
from pydantic import PrivateAttr
from typing_extensions import Self
from typing import Any, Generator
from enum import Enum
from .read_from_file import read_map
from .drone_factory import Drone, DroneFactory
from .basic_inheritance import Flyin
import copy
from io import TextIOWrapper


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
    _occupied: int = PrivateAttr(default=0)
    _neighbours: list[Any] = PrivateAttr(default=[])
    _drones_present: list[Drone] = PrivateAttr(default=[])

    @model_validator(mode='after')
    def validate_hub_rules(self) -> Self:
        if "-" in self.name:
            raise ValueError("Name cannot contain hyphens ('-')")
        return self

    def occupy(self, n: int) -> None:
        self._occupied += n

    def get_capacity(self) -> int:
        return self.max_drones - self._occupied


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
                raise ValueError("Invalid connection: Hub cannot"
                                 " be connected with itself.")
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
                    raise ValueError(f"Hub '{conn.hub1}' in connection "
                                     "doesn't exist.")
                conn.hub1 = hub_map[conn.hub1]
                x1, y1 = conn.hub1.get_position()
            if isinstance(conn.hub2, str):
                if conn.hub2 not in hub_map.keys():
                    raise ValueError(f"Hub '{conn.hub2}' in connection "
                                     "doesn't exist.")
                conn.hub2 = hub_map[conn.hub2]
                x2, y2 = conn.hub2.get_position()
            conn._middle_coor = ((x1 + x2) / 2, (y1 + y2) / 2)
        return self

    @model_validator(mode='after')
    def _initialize_drones(self) -> Self:
        self._drones = DroneFactory.create_drones(self.nb_drones,
                                                  self.start_hub.x,
                                                  self.start_hub.y,
                                                  self.start_hub.name)
        self.start_hub.occupy(self.nb_drones)
        self.start_hub._drones_present = self._drones.copy()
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
                if conn.get_hub1().name == hub.name:
                    hub._neighbours.append(conn.get_hub2())
                elif conn.get_hub2().name == hub.name:
                    hub._neighbours.append(conn.get_hub1())
                else:
                    continue
        return self

    def copy_all_hubs(self) -> list[Hub]:
        all_hubs = self.hubs + [self.start_hub, self.end_hub]
        return copy.deepcopy(all_hubs)

    def copy_all_drones(self) -> list[Drone]:
        return copy.deepcopy(self._drones)

    def copy_all_connections(self) -> list[Connection]:
        return copy.deepcopy(self.connections)

    def sort_priority_paths(self, ps: list[list[Hub | Connection]]) -> \
            list[list[Hub | Connection]]:

        def check_priority_count(path: list[Hub | Connection]) -> int:
            count = sum(1 for x in path if isinstance(x, Hub) and
                        x.zone == Zone.priority)
            return count
        return sorted(ps, key=lambda path: (len(path),
                                            -check_priority_count(path)))

    def BFS_all_paths(self) -> list[list[Hub | Connection]]:
        visited: list[list[Hub | Connection]] = []
        visited.append([self.start_hub])
        path: list[Hub | Connection] = []
        valid_paths: list[list[Hub | Connection]] = []
        while visited:
            path = visited.pop(0)
            current = path[-1]

            if isinstance(current, Hub) and current.name == self.end_hub.name:
                valid_paths.append(path)
                continue
            if len(valid_paths) >= 10:
                break
            if isinstance(current, Connection):
                if any(current.get_hub1().name == item.name for item in
                       path if isinstance(item, Hub)):
                    neighbour = current.get_hub2()
                else:
                    neighbour = current.get_hub1()
                new_path = list(path)
                new_path.append(neighbour)
                visited.append(new_path)
            else:
                for neighbour in current._neighbours:
                    if any(neighbour.name == p.name for p in
                           path if isinstance(p, Hub)):
                        continue
                    new_path = list(path)
                    if neighbour.zone == Zone.restricted:
                        for conn in self.connections:
                            if (conn.get_hub1().name == current.name and
                                conn.get_hub2().name == neighbour.name) or\
                                (conn.get_hub2().name == current.name and
                                    conn.get_hub1().name == neighbour.name):
                                new_path.append(conn)
                                break
                    elif neighbour.zone == Zone.blocked:
                        continue
                    else:
                        new_path.append(neighbour)
                    visited.append(new_path)

        valid_paths = self.sort_priority_paths(valid_paths)
        # for path in valid_paths:
        #     print("valid_path:", [v.name if hasattr(v, 'name') else \
        #                           f"{v.hub1.name}-{v.hub2.name}" \
        #                           for v in path])
        return valid_paths

    def simulation_generator(self) -> Generator[list[Drone], None, None]:

        def get_connection_capacity(h1: Hub, h2: Hub) -> int:
            for c in self.connections:
                if (c.get_hub1().name == h1.name and
                    c.get_hub2().name == h2.name) or\
                        (c.get_hub2().name == h1.name and
                         c.get_hub1().name == h2.name):
                    return c.get_capacity()
            return 0

        def send_drone(drone: Drone, previous_hub: Hub | Connection,
                       hub: Hub | Connection) -> None:
            next_x, next_y = hub.get_position()
            drone.set_next_position(next_x, next_y)
            if isinstance(hub, Hub):
                drone.set_current_hub(hub.name)
            else:
                drone.set_current_hub(f"{hub.get_hub1().name}-"
                                      f"{hub.get_hub2().name}")
            drone.moved = True
            hub._drones_present.append(drone)
            hub.occupy(1)
            previous_hub.occupy(-1)

        def single_turn_output(fd: TextIOWrapper) -> None:
            s = ""
            for drone in self._drones:
                if drone.get_position() == drone.get_next_position():
                    continue
                s = s + f"{drone.id}-{drone.current_hub} "
            fd.write(f"{s}\n")
            print(s)

        paths = self.BFS_all_paths()
        if not paths:
            print("No valid path from start to end is found.")
            return

        max_len = max(len(path) for path in paths)
        all_hubs = self.hubs + [self.start_hub, self.end_hub]

        def snapshot_state() -> dict[str, dict[int | str, Any]]:
            return {
                'hubs': {id(h): (h._occupied, list(h._drones_present))
                         for h in all_hubs},
                'conns': {id(c): (c._occupied, list(c._drones_present))
                          for c in self.connections},
                'drones': {d.id: (d.x, d.y, d.next_x, d.next_y, d.current_hub,
                                  d.moved) for d in self._drones}
            }

        def restore_state(snap: dict[str, dict[int | str, Any]]) -> None:
            for h in all_hubs:
                occupied, present = snap['hubs'][id(h)]
                h._occupied = occupied
                h._drones_present = list(present)
            for c in self.connections:
                occupied, present = snap['conns'][id(c)]
                c._occupied = occupied
                c._drones_present = list(present)
            for d in self._drones:
                x, y, next_x, next_y, hub_name, moved = snap['drones'][d.id]
                d.x, d.y, d.next_x, d.next_y, d.current_hub, d.moved = \
                    x, y, next_x, next_y, hub_name, moved

        def set_drone_state(snap: dict[str, Any]) -> None:
            for d in self._drones:
                x, y, next_x, next_y, hub_name, moved = snap['drones'][d.id]
                d.x, d.y, d.next_x, d.next_y, d.current_hub, d.moved = \
                    x, y, next_x, next_y, hub_name, moved

        def process_hub(previous_hub: Hub | Connection, hub: Hub | Connection,
                        next_hub: Hub | Connection) -> None:
            if previous_hub._occupied > 0 and hub.get_capacity() > 0:
                if isinstance(hub, Hub) and isinstance(previous_hub, Hub):
                    flow = min(hub.get_capacity(),
                               get_connection_capacity(previous_hub, hub))
                elif isinstance(previous_hub, Connection):
                    flow = hub.get_capacity()
                elif isinstance(hub, Connection) and isinstance(next_hub, Hub):
                    flow = min(hub.get_capacity(),
                               get_connection_capacity(previous_hub, next_hub))
                else:
                    return
                j = 0
                k = 0
                while j < flow and k < len(previous_hub._drones_present):
                    drone = previous_hub._drones_present[k]
                    if drone.id in frozen_ids or drone.moved is True:
                        k += 1
                        continue
                    previous_hub._drones_present.pop(k)
                    send_drone(drone, previous_hub, hub)
                    j += 1

        # history[i] = full state snapshot after i committed turns
        # (history[0] = initial state).
        # frozen_ids = drone ids forced to skip movement for
        # exactly the NEXT simulated turn.
        history = [snapshot_state()]
        frozen_ids: set[str] = set()

        while self.end_hub._occupied < self.nb_drones:
            for drone in self._drones:
                next_x, next_y = drone.get_next_position()
                drone.set_position(next_x, next_y)
                drone.moved = False

            # Backward tracking for all the hubs which share
            # the same index on a individual path
            for depth in range(1, max_len):
                for path in paths:
                    idx = max_len - depth
                    if idx >= len(path):
                        continue
                    hub = path[idx]
                    previous_hub = path[idx - 1]
                    next_hub = \
                        path[idx + 1] if idx < len(path) - 1 else self.end_hub
                    process_hub(previous_hub, hub, next_hub)

            # a drone is "stuck" if it was already on a connection at the
            # start of this turn and made no further progress this turn
            stuck = []
            for drone in self._drones:
                if drone.id in frozen_ids:
                    continue
                if drone.get_current_hub().find('-') != -1 and \
                   drone.get_position() == drone.get_next_position():
                    stuck.append(drone.id)

            if not stuck:
                frozen_ids = set()
                history.append(snapshot_state())
            else:
                if len(history) > 1:
                    history.pop()
                restore_state(history[-1])
                frozen_ids = set(stuck)

        out = open("output.txt", 'w')
        for snap in history[1:]:
            set_drone_state(snap)
            single_turn_output(out)
            yield self._drones
        out.close()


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
    create_map('maps/easy/02_simple_fork.txt')
