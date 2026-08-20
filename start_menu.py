import pygame as pg
import sys
from create_map import create_map
from visualizer import Visualizer

class StartMenu:
    def __init__(self):
        self.maps: list[dict[str, str]] = [{'name': 'Linear Path', 'path': 'maps/easy/01_linear_path.txt'},
                                           {'name': 'Simple Fork', 'path': 'maps/easy/02_simple_fork.txt'},
                                           {'name': 'Waiting Test', 'path': 'maps/easy/04_waiting_test.txt'},
                                           {'name': 'Basic Capacity', 'path': 'maps/easy/03_basic_capacity.txt'},
                                           {'name': 'Dead End Trap', 'path': 'maps/medium/01_dead_end_trap.txt'},
                                           {'name': 'Circular Loop', 'path': 'maps/medium/02_circular_loop.txt'},
                                           {'name': 'Priority Puzzle', 'path': 'maps/medium/03_priority_puzzle.txt'},
                                           {'name': 'Maze Nightmare', 'path': 'maps/hard/01_maze_nightmare.txt'},
                                           {'name': 'Capacity Hell', 'path': 'maps/hard/02_capacity_hell.txt'},
                                           {'name': 'Ultimate Challenge', 'path': 'maps/hard/03_ultimate_challenge.txt'},
                                           {'name': 'The Impossible Dream', 'path': 'maps/challenger/01_the_impossible_dream.txt'}]

    def start_menu(self):
        pg.init()
        available_fonts = pg.font.get_fonts()

        # Print the list of fonts
        for font in available_fonts:
            print(font)
        screen = pg.display.set_mode((2250, 1000))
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
                map = self.maps[i]
                x = 50
                y = 75 * (1 + i)
                button = pg.Rect(x, y, 215, 50)
                buttons.append(button)
                pg.draw.rect(screen, 'plum' if button.collidepoint(mouse) else 'darkslategray1', button, 0, 3)
                pg.draw.rect(screen, 'plum1' if button.collidepoint(mouse) else 'darkslategray2', pg.Rect(x - 3, y - 3, 219, 56), 3, 6)
                pg.draw.rect(screen, 'plum2' if button.collidepoint(mouse) else 'darkslategray3', pg.Rect(x - 6, y - 6, 225, 62), 3, 9)
                map_name = font.render(map['name'], True, 'midnightblue')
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
                                visualizer.render(drone_screen, background, (300, 0))
                            else:
                                exit()
                        i += 1

            pg.display.flip()


if __name__ == "__main__":
    start_menu = StartMenu()
    start_menu.start_menu()