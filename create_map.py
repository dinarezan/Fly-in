from typing import Any
from enum import Enum

class Zone(str, Enum):
    normal = 'normal'
    blocked = 'blocked'
    restricted = 'restricted'
    priority = 'priority'

class Colors():
    def __init__(self) -> None:
        """Initializing creates various colors attributes."""
        self.reset = '\033[0m'
        # Soft / Low-Intensity Text Colors (Muted Foreground)
        self.black = '\033[30m'
        self.red = '\033[31m'
        self.green = '\033[32m'
        self.yellow = '\033[33m'
        self.blue = '\033[34m'
        self.magenta = '\033[35m'
        self.cyan = '\033[36m'
        self.white = '\033[37m'
        self.dark_grey = '\033[90m'
        self.dark_sepia = '\033[38;5;94m'
        self.deep_purple = '\033[38;5;91m'

        def colorize(self, text: str, color_name: str) -> str:
            """Adds color to text or sets it to default when the color is not
            found within the class attributes.\n
            Keyword arguments:\n
            text: text to be colored\n
            color_name: name of the color
            """
            color_code = getattr(self, color_name.lower(), '')
            return f"{color_code}{text}{self.reset}"


class Hub():
    def __init__(self, hub: dict[str, Any]) -> None:
        self.name: str = hub['name']
        self.xy: tuple[int, int] = (hub['x'], hub['y'])
        self.zone: Zone = hub['zone']
        self.color: str = hub['color']
        self.max_drones: int = hub['max_drones']
        