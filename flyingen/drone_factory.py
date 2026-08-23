class Drone:
    """Drone class. Contains attributes reagrding its ID, position and future
    position."""
    def __init__(self, x: int, y: int, i: int, start_name: str) -> None:
        """Initializes a Drone object."""
        self.x: int | float = x
        self.y: int | float = y
        self.next_x: int | float = x
        self.next_y: int | float = y
        self.id: str = f"D{i}"
        self.current_hub: str = start_name
        self.moved: bool = False

    def set_position(self, x: int | float, y: int | float) -> None:
        """Sets Drone's (x, y) position."""
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int | float, int | float]:
        """Returns Drone's (x, y) position."""
        return (self.x, self.y)

    def set_next_position(self, x: int | float, y: int | float) -> None:
        """Sets Drone's (next_x, next_y) position."""
        self.next_x = x
        self.next_y = y

    def get_next_position(self) -> tuple[int | float, int | float]:
        """Returns Drone's (next_x, next_y) position."""
        return (self.next_x, self.next_y)

    def set_current_hub(self, hub_name: str) -> None:
        """Sets the name of the hub that corresponds to the (next_x, next_y)
        coordinates."""
        self.current_hub = hub_name

    def get_current_hub(self) -> str:
        """Returns the name of the hub on which drone is about to land."""
        return self.current_hub


class DroneFactory:
    """Factory creating Drone objects."""
    @staticmethod
    def create_drones(n: int, start_x: int, start_y: int, start_name: str) \
            -> list[Drone]:
        """Static method that creates and returns a list of *n* drones
        positioned on (*start_x*, *start_y*) coordinates with a hub name
        *start_name*."""
        drones = [Drone(start_x, start_y, i, start_name)
                  for i in range(1, n + 1)]
        return drones
