import pygame as pg
import sys
from .create_map import create_map
from .visualizer import Visualizer


class StartMenu:
    def __init__(self, maps: list[dict[str, str]]) -> None:
        self.maps: list[dict[str, str]] = maps

    def start_menu(self) -> None:
        pg.init()

        screen = pg.display.set_mode((2250, 1000))
        pg.display.set_caption("Fly-in")
        font = pg.font.SysFont('Georgia', 22)

        background = pg.image.load('images/space_background.jpg').convert()
        background = pg.transform.scale(background, (2250, 1000))

        dim_overlay = pg.Surface(background.get_size(), pg.SRCALPHA)
        dim_overlay.fill((0, 0, 0, 90))
        background.blit(dim_overlay, (0, 0))

        gray = pg.transform.grayscale(background)
        gray.set_alpha(40)
        background.blit(gray, (0, 0))

        screen.blit(background, (0, 0))
        drone_screen = pg.Surface((1950, 1000))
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
                                visualizer = Visualizer(map, 1950, 1000)
                                visualizer.render(drone_screen, background,
                                                  (300, 0))
                            else:
                                exit()
                        i += 1

            pg.display.flip()
