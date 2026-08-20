import pygame as pg
import sys
from create_map import create_map
from visualizer import Visualizer

class StartMenu:
    def __init__(self):
        self.maps: list[dict[str, str]] = [{'name': 'Linear Path', 'path': 'maps/easy/01_linear_path.txt'},
                                           {'name': 'Simple Fork', 'path': 'maps/easy/02_simple_fork.txt'},
                                           {'name': 'Basic Capacity', 'path': 'maps/easy/03_basic_capacity.txt'}]

    def start_menu(self):
        pg.init()
        screen = pg.display.set_mode((2500, 1000))
        font = pg.font.SysFont('Arial', 24)
        while True:
            screen.fill('grey20')
            mouse = pg.mouse.get_pos()

            buttons = []

            for i in range(len(self.maps)):
                map = self.maps[i]
                x = 50
                y = 100 * (1 + i)
                button = pg.Rect(x, y, 200, 100)
                buttons.append(button)
                pg.draw.rect(screen, 'darkseagreen1' if button.collidepoint(mouse) else 'darkslategray1', button)
                map_name = font.render(map['name'], True, 'black')
                screen.blit(map_name, (x + 10, y + 10))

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
                                visualizer = Visualizer(map, 2000, 1000)
                                visualizer.render()
                            else:
                                exit()
                        i += 1

            pg.display.update()


if __name__ == "__main__":
    start_menu = StartMenu()
    start_menu.start_menu()