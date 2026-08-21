from flyingen import StartMenu


if __name__ == "__main__":
    maps = [{'name': 'Linear Path',
             'path': 'maps/easy/01_linear_path.txt'},
            {'name': 'Simple Fork',
             'path': 'maps/easy/02_simple_fork.txt'},
            {'name': 'Waiting Test',
             'path': 'maps/easy/04_waiting_test.txt'},
            {'name': 'Basic Capacity',
             'path': 'maps/easy/03_basic_capacity.txt'},
            {'name': 'Dead End Trap',
             'path': 'maps/medium/01_dead_end_trap.txt'},
            {'name': 'Circular Loop',
             'path': 'maps/medium/02_circular_loop.txt'},
            {'name': 'Priority Puzzle',
             'path': 'maps/medium/03_priority_puzzle.txt'},
            {'name': 'Maze Nightmare',
             'path': 'maps/hard/01_maze_nightmare.txt'},
            {'name': 'Capacity Hell',
             'path': 'maps/hard/02_capacity_hell.txt'},
            {'name': 'Ultimate Challenge',
             'path': 'maps/hard/03_ultimate_challenge.txt'},
            {'name': 'The Impossible Dream',
             'path': 'maps/challenger/01_the_impossible_dream.txt'}]
    try:
        start_menu = StartMenu(maps)
        start_menu.start_menu()
    except Exception as e:
        print(e)
