from .basic_inheritance import Flyin


class Drone(Flyin):
    def __init__(self, x: int, y: int, i: int, start_name: str) -> None:
        self.x: int | float = x
        self.y: int | float = y
        self.next_x: int | float = x
        self.next_y: int | float = y
        self.id: str = f"D{i}"
        self.current_hub: str = start_name
        self.moved: bool = False

    def set_next_position(self, x: int | float, y: int | float) -> None:
        self.next_x = x
        self.next_y = y

    def get_next_position(self) -> tuple[int | float, int | float]:
        return (self.next_x, self.next_y)

    def set_current_hub(self, hub_name: str) -> None:
        self.current_hub = hub_name

    def get_current_hub(self) -> str:
        return self.current_hub


class DroneFactory:
    @staticmethod
    def create_drones(n: int, start_x: int, start_y: int, start_name: str) \
            -> list[Drone]:
        drones = [Drone(start_x, start_y, i, start_name)
                  for i in range(1, n + 1)]
        return drones
