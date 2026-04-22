*This project has been created as part of the 42 curriculum by trohain, oessobhi.*

# A-Maze-ing

## Description

**A-Maze-ing** is a terminal-based maze generator and solver written in Python. It reads a configuration file to set maze dimensions, entry/exit points, and generation options, then procedurally generates a maze. A unique "42" pattern is embedded at the center as a signature. The program computes the shortest path from entry to exit using BFS and renders the result in colorful ASCII art directly in the terminal.

The goal of this project is to explore maze generation algorithms, pathfinding, terminal rendering, and clean modular Python architecture within the constraints of the 42 curriculum. Specifically, the program:

- Generates a maze from a config file.
- Supports both perfect and imperfect maze generation.
- Visualizes the maze in the terminal with colors.
- Computes a valid path using BFS (with optional animation).
- Exports the generated maze and path to an output file.

The project is designed to be interactive and easily configurable through config values.

### Features

- Procedural maze generation using Recursive Backtracking (Iterative DFS)
- Shortest path solving using BFS
- Path animation in the terminal (step-by-step visualization)
- Deterministic generation based on a configurable seed
- 7 wall color themes (White, Yellow, Green, Red, Blue, Magenta, Cyan)
- Embedded 42 pattern at the maze center
- Perfect and imperfect (loop-containing) maze modes
- Output written to a file in hex-encoded format with path directions

---

## Instructions

### Requirements

- Python 3.10+
- pip
- make
- Code must follow the flake8 coding standard
- All functions must include type hints and pass mypy without errors

### Installation

Use the Makefile target:

```bash
make install
```

Current install rule performs an editable install:

```bash
python3 -m pip install --upgrade pip
python3 -m pip install -e .
```

### Lint and type-check

```bash
make lint
```

### Run

```bash
make run
```

or directly:

```bash
python3 a_maze_ing.py config.txt
```

### Clean temporary files

```bash
make clean
```

### Interactive Menu

Once the maze is displayed, you are presented with a menu:

```
=== A-Maze-ing ===
1. Regenerate New Maze
2. Show/Hide Solution Path  [OFF]
3. Change Wall Color
4. Animate Path Finding
Q. Quit
```

| Key | Action |
|-----|--------|
| `1` | Generate a brand new maze |
| `2` | Toggle the solution path overlay on/off |
| `3` | Cycle through 7 wall color themes |
| `4` | Animate the pathfinding step by step |
| `Q` | Quit the program |

---

## Config File

The project reads settings from config.txt.

The configuration file uses a simple `KEY=VALUE` format. Empty lines and lines starting with `#` (comments) are ignored.

Example:

```
# Default Configuration
WIDTH=20
HEIGHT=20
ENTRY=0, 0
EXIT=19, 19
OUTPUT_FILE=output_file.txt
PERFECT=True
SEED=42
```

### Config Keys Reference

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `WIDTH` | Integer (≥ 9) | Yes | Number of columns in the maze |
| `HEIGHT` | Integer (≥ 7) | Yes | Number of rows in the maze |
| `ENTRY` | `X, Y` tuple | Yes | Entry point coordinates (0-indexed) |
| `EXIT` | `X, Y` tuple | Yes | Exit point coordinates (0-indexed) |
| `OUTPUT_FILE` | String | Yes | Output file name (defaults to `output_file.txt` if empty) |
| `PERFECT` | `True` / `False` | Yes | Whether to generate a perfect maze (no loops) |
| `SEED` | Int / Float / String / `None` | No | Random seed for reproducible mazes |

**Validation rules:**

- `ENTRY` and `EXIT` must be within bounds and must not be the same cell
- `ENTRY` and `EXIT` must not overlap the 42 pattern
- `WIDTH` must be ≥ 9 and `HEIGHT` must be ≥ 7 to fit the 42 pattern
- Protected files (`Makefile`, `parsing.py`, `a_maze_ing.py`, `pyproject.toml`) cannot be used as `OUTPUT_FILE`

### Output File Format

The output file contains three sections separated by blank lines:

1. Hex-encoded grid — each row is a string of hexadecimal characters where each character encodes the four walls of a cell as a 4-bit integer (`N=1, E=2, S=4, W=8`)
2. Entry and exit coordinates — one per line as `X, Y`
3. Path directions — a string of `N`, `S`, `E`, `W` characters representing the shortest path

---

## Maze Generation Algorithm

This project uses randomized depth-first search (DFS backtracking).

### How It Works

1. Start from the first cell.
2. Shuffle neighbors using the seeded random generator.
3. Visit an unvisited neighbor and remove the wall between both cells.
4. Continue until dead-end, then backtrack with a stack.
5. Repeat until all reachable cells are processed.

### Why This Algorithm?

We chose this algorithm for several reasons:

- Simple to implement and debug.
- Produces clean maze corridors.
- Deterministic with seed (useful for testing and reproducibility).
- Easy to extend into perfect/imperfect variants.

---

## Reusable Components

The `MazeGenerator` class in `mazegen.py` is designed to be fully reusable and importable:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=20, entry=(0,0), exit_=(19,19),
                     perfect=True, output_file="out.txt", seed=42)
grid = maze.creat_grid()
maze.place_42_pattern(grid)
maze.blocked(grid)
maze.generate_maze(grid)
path = maze.shortest_path(grid)
path_coords = maze.path_to_coords(path)
maze.write_output(grid, path)
```

**Reusable methods:**

| Method | Description |
|--------|-------------|
| `creat_grid()` | Creates a blank 2D grid of `Cell` objects |
| `generate_maze(grid)` | Carves passages using iterative DFS |
| `place_42_pattern(grid)` | Embeds the 42 digit pattern at the center |
| `shortest_path(grid)` | Returns BFS shortest path as direction list |
| `path_to_coords(path)` | Converts direction path to `(x, y)` coordinates |
| `break_random_walls(grid)` | Adds random loops for imperfect mazes |
| `write_output(grid, path)` | Writes hex-encoded maze + path to file |
| `is_fully_closed(cell)` | Returns `True` if all 4 walls of a cell are intact |
| `encode_grid(grid)` | Returns hex-string representation of the grid |

The `__init__.py` exposes `MazeGenerator` for use as a package:

```python
from a_maze_ing import MazeGenerator
```

The `parsing.py` module is also independently reusable for validating and loading `key=value` config files with custom validation logic.

---

## Team and Project Management

### Team Members

| Member | Role |
|--------|------|
| **oessobhi** | Maze generation algorithm (`mazegen.py`), BFS pathfinding, cell encoding and output file format, 42 pattern logic |
| **trohain** | Terminal rendering (`render_in_ascii`), config parsing (`parsing.py`), interactive menu and animation, wall color theming |

### Planning:

Initial plan:

1. Build core data structures.
2. Implement perfect generation.
3. Add config parser and validation.
4. Add pathfinding.
5. Add terminal display and polish.

How it evolved:

- Added imperfect mode after the perfect version was stable.
- Added animation and color options to improve usability.
- Spent more time than expected on config validation and output formatting.


### What Could Be Improved

- The wall connector rendering (box-drawing characters) relies on the `pixel` grid rather than the original cell graph, which makes alignment sensitive to terminal font and width — a direct cell-graph renderer would be more robust
- Multiple maze generation algorithms (Prim's, Kruskal's, Wilson's) could be offered as config options
- A proper test suite would improve confidence during refactoring

### Tools Used

- Python 3.10+
- pip
- make
- flake8
- mypy
- git and GitHub

## Resources

### Maze Generation

- Maze Generation Algorithm — Jamis Buck's Blog: https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap
- Wikipedia — Maze generation algorithm: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Think Labyrinth: Maze Algorithms: http://www.astrolog.org/labyrnth/algrithm.htm

### Pathfinding

- Wikipedia — Breadth-First Search: https://en.wikipedia.org/wiki/Breadth-first_search
- Redblobgames — BFS Pathfinding: https://www.redblobgames.com/pathfinding/a-star/introduction.html

### Python

- Python collections.deque documentation: https://docs.python.org/3/library/collections.html#collections.deque
- Python os.path documentation: https://docs.python.org/3/library/os.path.html

### AI Usage

AI was used as a development assistant for limited tasks:

- Debugging the box-drawing wall connector lookup table and neighbor logic
- Suggesting the inline neighbor-detection approach for the render loop
- Reviewing and improving selected functions.

AI was not used to write the core maze generation or pathfinding algorithms — those were implemented and understood by the team directly.
