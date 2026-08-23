import pygame as pg
import sys
from .create_map import create_map
from .visualizer import Visualizer


class StartMenu:
    """StartMenu is a starter class that has to be initialized with the maps.
    Contains a method start_menu() that renders a user interface."""
    def __init__(self, maps: list[dict[str, str]]) -> None:
        """Initializes StartMenu class with a list of maps that can be
         visualized."""
        self.maps: list[dict[str, str]] = maps

    def start_menu(self) -> None:
        """Initializes a pygame window with a background and buttons,
        each representing one map.\n
        Initializes a Visualizer class with a chosen map."""
        pg.init()
        screen_w, screen_h = max(pg.display.get_desktop_sizes())
        screen_w, screen_h = screen_w - 100, screen_h - 100

        screen = pg.display.set_mode((screen_w, screen_h))
        pg.display.set_caption("Fly-in")
        font = pg.font.SysFont('Georgia', 20)

        background = pg.image.load('images/space_background.jpg').convert()
        background = pg.transform.scale(background, (screen_w, screen_h))

        dim_overlay = pg.Surface(background.get_size(), pg.SRCALPHA)
        dim_overlay.fill((0, 0, 0, 90))
        background.blit(dim_overlay, (0, 0))

        gray = pg.transform.grayscale(background)
        gray.set_alpha(40)
        background.blit(gray, (0, 0))

        screen.blit(background, (0, 0))
        drone_screen = pg.Surface((screen_w - 300, screen_h))
        drone_screen.blit(background, (-300, 0))
        screen.blit(drone_screen, (300, 0))

        while True:
            mouse = pg.mouse.get_pos()
            buttons = []

            for i in range(len(self.maps)):
                m = self.maps[i]
                x = 50
                y = 75 * (1 + i)
                button = pg.Rect(x, y, 215, 50)
                buttons.append(button)
                pg.draw.rect(screen, 'plum' if button.collidepoint(mouse)
                             else 'darkslategray1', button, 0, 3)
                pg.draw.rect(screen, 'plum1' if button.collidepoint(mouse) else
                             'darkslategray2',
                             pg.Rect(x - 3, y - 3, 219, 56), 3, 6)
                pg.draw.rect(screen, 'plum2' if button.collidepoint(mouse) else
                             'darkslategray3',
                             pg.Rect(x - 6, y - 6, 225, 62), 3, 9)
                map_name = font.render(m['name'], True, 'midnightblue')
                screen.blit(map_name, (x + 10, y + 15))

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.MOUSEBUTTONDOWN:
                    i = 0
                    for button in buttons:
                        map_path = self.maps[i]['path']
                        if button.collidepoint(mouse):
                            map = create_map(map_path)
                            if map:
                                visualizer = Visualizer(map, screen_w - 300,
                                                        screen_h)
                                visualizer.render(drone_screen, background,
                                                  (300, 0))
                            else:
                                exit()
                        i += 1

            pg.display.flip()
