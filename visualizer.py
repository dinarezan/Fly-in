import pygame as pg
from create_map import create_map, Map, Hub, Connection, Drone
from typing import Any

class Visualizer:
    def __init__(self, map: Map):
        self.all_hubs: list[Hub] = map.get_all_hubs()
        self.all_drones: list[Drone] = map.get_all_drones()
        self.min_x: int = min([hub.x for hub in self.all_hubs])
        self.max_x: int = max([hub.x for hub in self.all_hubs])
        self.min_y: int = min([hub.y for hub in self.all_hubs])
        self.max_y: int = max([hub.y for hub in self.all_hubs])
        self.hubs: dict[str, dict[str, str | tuple[int, int]]] = {}
        self.drones: list[dict[str, Any]] = []
        self.connections: list[tuple[str, str]] = map.get_simple_connections()

    def scale_coords(self, screen_w: int = 800, screen_h: int = 600, padding: int = 50) -> None:
        delta_x = self.max_x - self.min_x
        delta_y = self.max_y - self.min_y
        self.hubs.clear()
        self.drones.clear()
        # Process hubs
        for hub in self.all_hubs:
            scaled_x = int(screen_w / 2 if delta_x == 0 else padding + (hub.x - self.min_x) / delta_x * (screen_w - 2 * padding))
            scaled_y = int(screen_h / 2 if delta_y == 0 else padding + (hub.y - self.min_y) / delta_y * (screen_h - 2 * padding))
            hub.set_position(scaled_x, scaled_y)
            self.hubs[hub.name] = {"color": hub.color, "pos": (hub.x, hub.y)}
        # Process drones
        for drone in self.all_drones:
            scaled_x = int(screen_w / 2 if delta_x == 0 else padding + (drone.x - self.min_x) / delta_x * (screen_w - 2 * padding))
            scaled_y = int(screen_h / 2 if delta_y == 0 else padding + (drone.y - self.min_y) / delta_y * (screen_h - 2 * padding))
            drone.set_position(scaled_x, scaled_y)
            self.drones.append({"id": drone.id, "pos": (drone.x, drone.y)})


    def render(self) -> None:
        pg.init()
        screen = pg.display.set_mode((800, 600))
        pg.display.set_caption("Fly-in Visualizer")
        clock = pg.time.Clock()
        font = pg.font.SysFont("Arial", 14)
        self.scale_coords()

        running = True
        while running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    running = False
            # Screen fill
            screen.fill('black')
            # Draw connections
            for hub1, hub2 in self.connections:
                pg.draw.line(screen, 'red', self.hubs[hub1]["pos"], self.hubs[hub2]["pos"], 2)
            # Draw hubs
            for name, hub_data in self.hubs.items():
                pg.draw.circle(screen, hub_data["color"], hub_data["pos"], 18)
            # Draw drones
            for drone in self.drones:
                pg.draw.circle(screen, 'yellow', drone["pos"], 18)
            pg.display.flip()
            clock.tick(60)
        pg.quit()


if __name__ == "__main__":
    map = create_map('maps/easy/02_simple_fork.txt')
    if map:
        visualizer = Visualizer(map)
        visualizer.render()
    else:
        exit()
