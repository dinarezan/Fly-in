import pygame as pg
from create_map import create_map, Map, Hub, Connection, Drone
from typing import Any
from collections.abc import Callable


class Visualizer:
    def __init__(self, map: Map, simulation_generator: Callable) -> None:
        self.hubs: list[Hub] = map.copy_all_hubs()
        self.drones: list[Drone] = map.copy_all_drones()
        self.connections: list[Connection] = map.connections

        self.sim_gen: Callable = simulation_generator
        self.anim_progress: float = 1.0
        self.move_duration: int = 1000

    def scale_coords(self, screen_w: int = 800, screen_h: int = 600, padding: int = 50) -> None:
        min_x = min([hub.x for hub in self.hubs])
        max_x = max([hub.x for hub in self.hubs])
        min_y = min([hub.y for hub in self.hubs])
        max_y = max([hub.y for hub in self.hubs])
        delta_x = max_x - min_x
        delta_y = max_y - min_y
        # Process hubs
        for hub in self.hubs:
            scaled_x = int(screen_w / 2 if delta_x == 0 else padding + (hub.x - min_x) / delta_x * (screen_w - 2 * padding))
            scaled_y = int(screen_h / 2 if delta_y == 0 else padding + (hub.y - min_y) / delta_y * (screen_h - 2 * padding))
            hub.set_position(scaled_x, scaled_y)
        # Process drones
        for drone in self.drones:
            scaled_x = int(screen_w / 2 if delta_x == 0 else padding + (drone.x - min_x) / delta_x * (screen_w - 2 * padding))
            scaled_y = int(screen_h / 2 if delta_y == 0 else padding + (drone.y - min_y) / delta_y * (screen_h - 2 * padding))
            drone.set_position(scaled_x, scaled_y)


    def render(self) -> None:
        pg.init()
        screen = pg.display.set_mode((800, 600))
        pg.display.set_caption("Fly-in Visualizer")
        clock = pg.time.Clock()
        self.scale_coords()

        NEXT_TURN = pg.USEREVENT + 1
        pg.time.set_timer(NEXT_TURN, self.move_duration)

        running = True
        while running:
            dt = clock.tick(60)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    running = False
                elif event.type == NEXT_TURN:
                    try:
                        self.drones = next(self.sim_gen())
                        self.anim_progress = 0.0
                    except StopIteration:
                        print("Simulation complete!")

            if self.anim_progress < 1.0:
                self.anim_progress += dt / self.move_duration
                self.anim_progress = min(1.0, self.anim_progress)
            # Screen fill
            screen.fill('black')
            # Draw connections
            for conn in self.connections:
                pg.draw.line(screen, 'white', conn.hub1.get_position(), conn.hub2.get_position(), 2)
            # Draw hubs
            for hub in self.hubs:
                pg.draw.circle(screen, hub.color, hub.get_position(), 18)
            # Draw moving drones
            for drone in self.drones:
                start_x, start_y = drone.get_position()
                end_x, end_y = drone.get_next_position()
                curr_x = int(start_x + (end_x - start_x) * self.anim_progress)
                curr_y = int(start_y + (end_y - start_y) * self.anim_progress)
                pg.draw.circle(screen, 'yellow', (curr_x, curr_y), 18, 2)

            pg.display.flip()
        pg.quit()


if __name__ == "__main__":
    map = create_map('maps/easy/02_simple_fork.txt')
    if map:
        visualizer = Visualizer(map)
        visualizer.render()
    else:
        exit()
