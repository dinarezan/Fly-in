import pygame as pg
from .hub import Hub
from .connection import Connection
from .create_map import Map
from .drone_factory import Drone
from typing import Generator


class Visualizer:
    """Visualizer is a class capable of rendering one map of hubs,
    connections and drones. Contains methods for scaling all the map
    regarding size of the display."""
    def __init__(self, map: Map, screen_w: int, screen_h: int) -> None:
        """Initializes a Visualizer class with a map object and screen
        dimensions. Creates a copy of map attributes and scales hubs to
        the given screen dimensions."""
        self.hubs: list[Hub] = map.copy_all_hubs()
        self.drones: list[Drone] = map.copy_all_drones()
        self.connections: list[Connection] = map.copy_all_connections()

        self.sim_gen: Generator[list[Drone], None, None] = \
            map.simulation_generator()
        self.anim_progress: float = 1.0
        self.move_duration: int = 1000

        # 1. Store initial unscaled map bounds ONCE before mutating hubs
        self.screen_w: int = screen_w
        self.screen_h: int = screen_h
        self.min_x = min(hub.x for hub in self.hubs)
        self.max_x = max(hub.x for hub in self.hubs)
        self.min_y = min(hub.y for hub in self.hubs)
        self.max_y = max(hub.y for hub in self.hubs)

        # 2. Scale hubs ONCE
        self.scale_hubs(screen_w, screen_h)
        self.drone_img = self.get_circular_image('images/drone.png', 30)
        self.rainbow_img = self.get_circular_image('images/rainbow.png', 22)

    def map_to_screen(self, x: float, y: float, screen_w: int, screen_h: int,
                      padding: int = 100) -> tuple[int, int]:
        """Converts raw map (x, y) to screen pixels.
        Returns a tuple (scaled_x, scaled_y)."""
        delta_x = self.max_x - self.min_x if self.max_x != self.min_x else 1
        delta_y = self.max_y - self.min_y if self.max_y != self.min_y else 1

        scaled_x = int(padding + (x - self.min_x) /
                       delta_x * (screen_w - 2 * padding))
        scaled_y = int(padding + (y - self.min_y) /
                       delta_y * (screen_h - 2 * padding))
        return scaled_x, scaled_y

    def scale_hubs(self, screen_w: int, screen_h: int,
                   padding: int = 100) -> None:
        """Scales hub coordinates to the screen size in pixels and updates them
        in connections refering to them."""
        for hub in self.hubs:
            sx, sy = self.map_to_screen(hub.x, hub.y,
                                        screen_w, screen_h, padding)
            hub.set_position(sx, sy)

        hub_map = {hub.name: hub for hub in self.hubs}
        for conn in self.connections:
            conn.hub1 = hub_map[conn.get_hub1().name]
            conn.hub2 = hub_map[conn.get_hub2().name]

    def get_circular_image(self, file_path: str, radius: int) -> pg.Surface:
        """Loads an image from a file_path and creates a scaled image based
        on a required radius. Returns an image as a pygame.Surface."""
        img = pg.image.load(file_path).convert_alpha()
        scaled_img = pg.transform.scale(img, (radius * 2, radius * 2))
        return scaled_img

    def render(self, screen: pg.Surface, background: pg.Surface,
               offset: tuple[int, int]) -> None:
        """Renders a map with moving drones. Takes arguments from a start menu,
        creating visuals inside an existing pygame window.
        Calls a generator of drone movements. Interpolates drones' positions to
        create a smooth movement lasting 1 second. When all the drones reach
        their goal, leaves the drone state on screen and returns to the start
        menu."""
        font = pg.font.SysFont("Georgia", 14)
        big_font = pg.font.SysFont("Georgia", 24, True)
        clock = pg.time.Clock()

        main_display = pg.display.get_surface()

        NEXT_TURN = pg.USEREVENT + 1
        pg.time.set_timer(NEXT_TURN, self.move_duration)
        turn_counter = 0

        running = True
        while running:
            dt = clock.tick(60)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                elif event.type == NEXT_TURN:
                    try:
                        self.drones = next(self.sim_gen)
                        self.anim_progress = 0.0
                        turn_counter += 1
                    except StopIteration:
                        print("Simulation complete!")
                        pg.image.save(screen, "pygame.jpg")
                        pg.time.set_timer(NEXT_TURN, 0)
                        running = False

            if self.anim_progress < 1.0:
                self.anim_progress += dt / self.move_duration
                self.anim_progress = min(1.0, self.anim_progress)

            screen.blit(background, (-300, 0))

            # 1. Draw connections
            for conn in self.connections:
                pg.draw.line(screen, 'white', conn.get_hub1().get_position(),
                             conn.get_hub2().get_position(), 2)
                label = font.render(str(conn.max_link_capacity), True, 'white')
                mid_x = (conn.get_hub1().x + conn.get_hub2().x) / 2
                mid_y = (conn.get_hub1().y + conn.get_hub2().y) / 2
                screen.blit(label, (mid_x + 20, mid_y - 20))

            # 2. Draw hubs
            for hub in self.hubs:
                hx, hy = hub.get_position()
                try:
                    pg.draw.circle(screen, hub.color, (hx, hy), 22)
                except ValueError:
                    image_rect = self.rainbow_img.get_rect(center=(hx, hy))
                    screen.blit(self.rainbow_img, image_rect.topleft)
                pg.draw.circle(screen, 'white', (hx, hy), 23, 2)
                label = font.render(hub.name, True, 'white')
                screen.blit(label, (hx + 22, hy - 22))
                capacity = font.render(str(hub.max_drones), True, 'white')
                screen.blit(capacity, (hx - 5, hy - 7))

            # 3. Draw moving drones
            for drone in self.drones:
                raw_start_x, raw_start_y = drone.get_position()
                raw_end_x, raw_end_y = drone.get_next_position()

                start_x, start_y = self.map_to_screen(raw_start_x,
                                                      raw_start_y,
                                                      self.screen_w,
                                                      self.screen_h)
                end_x, end_y = self.map_to_screen(raw_end_x, raw_end_y,
                                                  self.screen_w, self.screen_h)

                curr_x = int(start_x + (end_x - start_x) * self.anim_progress)
                curr_y = int(start_y + (end_y - start_y) * self.anim_progress)

                image_rect = self.drone_img.get_rect(center=(curr_x, curr_y))
                screen.blit(self.drone_img, image_rect.topleft)
                pg.draw.circle(screen, 'purple', (curr_x, curr_y), 32, 2)
                pg.draw.circle(screen, 'white', (curr_x, curr_y), 34, 2)

            label = big_font.render(f"Turn count: {turn_counter}",
                                    True, 'white')
            screen.blit(label, (self.screen_w - 250, self.screen_h - 100))
            main_display.blit(screen, offset)
            pg.display.flip()
