*This project has been created as part of the 42 curriculum by drezan*

# Fly-in
![Graphical interface](images/readme_img.png)

## Description
The aim of the project is to design an efficient drone routing system that navigates multiple drones through connected zones while minimizing simulation turns and handling movement constraints. The project icludes the visual representation of the map and simulation of the drone movement.

### Pathfinfing and Algorithm Requirements
Drones may move simultaneously. The algorithm must schedule paths to maximize throughput and avoid unnecessary delays.
The solver must handle:
- Distribution of drones across multiple paths.
- Strategic waiting when movement is not possible.
- Avoidance of path conflicts and deadlocks.
The algorithm must take into account:
- Path lengths, including movement costs associated with zone types (e.g., restricted or priority).
- Turn scheduling, to prevent drones from colliding or blocking each other.
- Graph structure, to determine available disjoint or overlapping paths.
- Zone capacity constraints (max_drones) and connection capacity (max_link_capacity).

### Zone Occupancy Rules
- By default, a zone may contain at most one drone at any given simulation turn.
- Zones with max_drones=N metadata can contain up to N drones simultaneously.
- The only special exceptions to occupancy rules are:
- The start zone: all drones begin here and may share the space initially.
- The end zone: multiple drones can arrive here and are considered delivered.
- Two drones may not enter the same zone on the same turn unless the zone’s capacity allows it.
- A drone may not move into a zone that would exceed its maximum capacity.
- Connection capacity (max_link_capacity) defined on connections limits how many drones can traverse the same connection simultaneously.
- Drones may move simultaneously, as long as all capacity constraints are respected.

## Instructions

### Requirements

- Python 3.10 or later
- pip
- virtualenv

### Makefile Commands

````bash
make install      # Create the virtual environment & Install dependencies
make run          # Run the program
make debug        # Run in debug mode using pdb
make lint         # Execute flake8 and mypy checks
make lint-strict  # Execute mypy with the --strict flag
make clean-venv   # Remove the virtual environment
make clean        # Remove mypy and pycache directories
````

### Usage - Setup and run

````bash
# Step 1: Create the virtual environment & Install dependencies from requirements.txt
make install

# Step 2: Run the program
make run
````

## Configuration File Format

Map files are plain `.txt` files, one directive per line. Lines starting with `#` or blank lines are ignored.

```
# Easy Level 2: Simple fork with two paths
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: junction 1 0 [color=yellow max_drones=2]
hub: path_a 2 1 [color=blue]
hub: path_b 2 -1 [color=blue]
hub: path_c 3 0 [zone=restricted color=blue]
end_hub: goal 4 0 [color=red max_drones=3]

connection: start-junction [max_link_capacity=2]
connection: junction-path_a
connection: junction-path_b
connection: path_a-path_c
connection: path_b-path_c
connection: path_c-goal
```

- `nb_drones: <n>` — number of drones to simulate.
- `start_hub: <name> <x> <y> [<key>=<value> ...]` / `end_hub: ...` — exactly one of each, required.
- `hub: <name> <x> <y> [<key>=<value> ...]` — any number of intermediate hubs. Optional bracketed keys: `color`, `zone` (`normal`/`blocked`/`restricted`/`priority`), `max_drones`.
- `connection: <hub1>-<hub2> [max_link_capacity=<n>]` — links two hubs by name.

Every field read from the file is validated by the `Map`/`Hub`/`Connection` Pydantic models before the simulation runs (types, value ranges, duplicate names/coordinates, dangling connection references, etc.) — the map is rejected with a descriptive error if anything doesn't check out.

## Algorithm

### Pathfinding with BFS

Before any drone can be scheduled, the simulator needs to know *which* routes through the map are even usable — that's the job of `Map.BFS_all_paths()`. Rather than computing a single shortest path, it deliberately searches for several alternative routes, because the project's throughput requirement means drones often need to be spread across multiple paths instead of funneling through one bottleneck. Breadth-first search is a natural fit here: expanding hub-by-hub in order of distance from `start_hub` guarantees that shorter, cheaper routes are discovered before longer ones, which keeps the later sorting step meaningful and avoids wasting search effort on needlessly long detours.

The search starts from `start_hub` and expands outward using each hub's precomputed `_neighbours` list, exploring the graph level by level until up to 10 candidate paths reaching `end_hub` have been found. Each path is stored as an alternating list of `Hub` and `Connection` objects rather than just hub names, which lets a single path carry per-step metadata that later stages of the simulation depend on:

- **`blocked` zones** are skipped entirely — a neighbouring blocked hub is never added to a path, so no route the simulator considers can ever require passing through one.
- **`restricted` zones** are still reachable, but the `Connection` object leading into them is inserted into the path as an extra step. This effectively costs the drone one additional turn to cross, modelling the "movement cost associated with zone types" requirement without needing a separate weighted-edge representation — the same alternating `Hub`/`Connection` list format used everywhere else in the codebase is reused to encode cost.
- **`normal`/`priority` zones** are added to the path directly, with no extra cost.
- A hub already visited earlier in the same path is skipped, which prevents cycles and keeps the search from looping indefinitely on graphs with loops.

Once 10 valid paths have been found (or the graph is exhausted), the search stops — this cap keeps pathfinding fast on larger maps while still giving the turn-scheduling stage enough alternative routes to distribute drones across. `sort_priority_paths()` then orders the results by path length first (shortest first), and, among paths of equal length, by how many `priority` zones they pass through (most first). This ordering means that when drones are later assigned to paths, they default to the fastest available route, and ties are broken in favour of routes that satisfy the project's "priority zone" preference rather than an arbitrary one.

### Multiple Path Simultanious Backtracking

Having several candidate paths is only useful if drones can actually be moved along all of them at once, safely. This is where the project's hardest requirement lives: drones move simultaneously, so every turn has to be resolved as a single atomic step where all capacity, connection, and occupancy constraints hold at once — a naive "move each drone one at a time" approach could easily let two drones swap into each other's zone illegally, or let one drone claim capacity that should have gone to another. `Map.simulation_generator()` solves this by processing every candidate path from `BFS_all_paths()` together, turn by turn, and treating an entire turn as something that either fully commits or gets undone:

1. **Backward sweep per turn** — for each depth level (from the path's far end back to the start), `process_hub()` checks whether drones waiting on the previous step can flow into the current step. The number of drones allowed to move (`flow`) is capped by whichever is smaller: the destination hub's remaining `max_drones` capacity, or the connecting link's `max_link_capacity`. Processing from the end of each path backward is the key trick that makes simultaneous movement work correctly: it guarantees a hub only accepts drones from behind it *after* it has already had the chance to release its own drones forward in the same turn, so capacity freed up further along a path is immediately available to the drones behind it, instead of only becoming available on the following turn.
2. **Deadlock detection** — after a turn is tentatively applied, any drone that was already mid-connection at the start of the turn and made no further progress is flagged as **stuck**. This can happen when several paths compete for the same limited hub or connection capacity and the order they were processed in left one drone with nowhere to go — exactly the kind of path conflict the algorithm requirements call out as something to avoid.
3. **Backtracking** — if any drone is stuck, the entire turn is rolled back to the last committed state (via `snapshot_state()`/`restore_state()`), rather than trying to patch up just the affected drone. The stuck drones' ids are then frozen so that on the retry they are skipped entirely, giving other drones — who may have been queued behind them for the same slot — the chance to move into the space they were blocking instead. This repeats, retrying and freezing progressively more stuck drones if necessary, until a turn commits with no stuck drones at all. In effect, this trades a small amount of wasted recomputation (redoing a turn) for a guarantee that the algorithm always makes forward progress and never gets permanently deadlocked, without having to detect and resolve conflicts analytically before they happen.
4. Each committed turn's drone positions are written to `output.txt` and yielded to the caller (the visualizer) as the new drone state, until every drone has reached `end_hub`. Because only fully-committed, conflict-free turns are ever yielded, the visualizer never has to know about or handle a rolled-back turn — it simply animates the sequence of valid states it's given.

## Design Choices


### Visual Representation

Visual representation is crucial for this project for a programmer's and user's understanding of the drone movements, since reading text files with movements doesn't ensure correctness of the path and drone movement. Visual interface was developed in an early stage of the developement because of its importance in debugging the code.

The visual layer is built with `pygame` and split into two pieces:

- **`StartMenu`** (`start_menu.py`) renders a space-themed background and a scrollable list of buttons, one per available map. Clicking a map button calls `create_map()` to parse and validate it; if parsing fails, the program exits, otherwise a `Visualizer` is created for that map.
- **`Visualizer`** (`visualizer.py`) owns the simulation's on-screen rendering:
  - Hub coordinates from the map file are captured once, then rescaled to fit the drawing area with padding via `map_to_screen()`/`scale_hubs()`, so maps of any coordinate range fill the window consistently.
  - Hubs are drawn as circles in their configured `color` (falling back to a rainbow icon if the color is invalid), labelled with their name and `max_drones` capacity.
  - Connections are drawn as lines between hubs, labelled with their `max_link_capacity`.
  - Drones are drawn as circular icons and animated smoothly between hubs: each simulation turn (driven by a `pg.USEREVENT` timer) updates each drone's target position, and `anim_progress` linearly interpolates the drone's screen position between its previous and next hub over `move_duration` milliseconds, rather than jumping instantly.
  - A running turn counter is drawn each frame, and when the simulation generator is exhausted, the final frame is saved to `pygame.jpg` before the render loop exits.


## Resources
- https://pydantic.dev/docs/validation/
- https://www.pygame.org/docs/
- https://medium.com/@tahsinsoyakk/breadth-first-search-bfs-a-comprehensive-guide-4672bbc5e48c
- https://www.geeksforgeeks.org/python/
- https://medium.com/@amit25173/pygame-fonts-guide-for-beginners-e2ec8bf7671c
- https://www.geeksforgeeks.org/python/creating-start-menu-in-pygame/

### AI Usage
Claude and Gemini were used to:
- write README.md
- resolve mypy errors
- pydantic private attributes implementation
- resolve snapshots and the restoring history during simulation
- python object copying strategies
- help with pygame specific tasks
- running visualizer from start_menu without initializing new pygame display
- creating a circular image in the visualizer
- blurring a background in a visualizer
