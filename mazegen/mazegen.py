import random
from collections import deque
from typing import Optional, Any


class MazeGenerator:

    class Cell:

        def __init__(self, x: int, y: int) -> None:
            """Initialize a fully-walled unvisited cell at (x, y)."""
            self.x = x
            self.y = y
            self.visited: bool = False
            self.walls: dict[str, bool] = {
                "N": True,
                "E": True,
                "S": True,
                "W": True
            }

    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit_: tuple[int, int], perfect: bool, output_file: str,
                 seed: Optional[int] = None) -> None:
        """Initialize the MazeGenerator with maze dimensions and settings."""
        self.width = width
        self.height = height
        self.exit_ = exit_
        self.entry = entry
        self.perfect = perfect
        self.output_file = output_file
        self.seed = seed
        self.opposite: dict[str, str] = {
            "N": "S",
            "E": "W",
            "S": "N",
            "W": "E"
        }
        self.wall_bits: dict[str, int] = {
            "N": 1,
            "E": 2,
            "S": 4,
            "W": 8
        }
        self.directions: dict[str, tuple[int, int]] = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0)
        }

    def creat_grid(self) -> list:
        """Create and return a 2D grid of Cell objects."""
        grid = []

        for y in range(self.height):
            row = []
            for x in range(self.width):
                row.append(MazeGenerator.Cell(x, y))
            grid.append(row)

        return grid

    def get_neighbors(self, cell: 'MazeGenerator.Cell', grid: list) -> dict:
        """Return valid cardinal neighbors of a cell keyed by direction."""

        neighbors: dict[str, MazeGenerator.Cell] = {}
        x, y = cell.x, cell.y
        if y > 0:
            neighbors["N"] = grid[y - 1][x]
        if x < self.width - 1:
            neighbors["E"] = grid[y][x + 1]
        if y < self.height - 1:
            neighbors["S"] = grid[y + 1][x]
        if x > 0:
            neighbors["W"] = grid[y][x - 1]
        return neighbors

    def remove_wall(self, cell: 'MazeGenerator.Cell',
                    neighbor: 'MazeGenerator.Cell', direction: str) -> None:
        """Remove the shared wall between cell and neighbor."""
        cell.walls[direction] = False
        neighbor.walls[self.opposite[direction]] = False

    def get_unvisited_neighbors(self, cell: 'MazeGenerator.Cell',
                                grid: list) -> dict:
        """Return only unvisited neighbors of a cell keyed by direction."""
        neighbors = self.get_neighbors(cell, grid)

        unvisited_neighbors = {}
        for direction in neighbors:
            neighbor = neighbors[direction]
            if not neighbor.visited:
                unvisited_neighbors[direction] = neighbor

        return unvisited_neighbors

    def dfs_algo(self, cell: 'MazeGenerator.Cell',
                 grid: list) -> Optional['MazeGenerator.Cell']:
        """Pick a random unvisited neighbor, remove wall, and return it."""
        raw_unvisited = self.get_unvisited_neighbors(cell, grid)
        unvisited: dict[str, 'MazeGenerator.Cell'] = raw_unvisited

        if not unvisited:
            return None

        direction = random.choice(list(unvisited.keys()))
        neighbor = unvisited[direction]
        self.remove_wall(cell, neighbor, direction)
        neighbor.visited = True

        return neighbor

    def generate_maze(self, grid: list) -> None:
        """Carve passages through the grid using iterative DFS backtracker."""
        stack = []

        unvisited = [
            grid[y][x]
            for y in range(self.height)
            for x in range(self.width)
            if not grid[y][x].visited
        ]
        start = random.choice(unvisited)

        start.visited = True
        stack.append(start)

        while stack:
            current = stack[-1]

            next_cell = self.dfs_algo(current, grid)
            if next_cell:
                stack.append(next_cell)
            else:
                stack.pop()

    def is_fully_closed(self, cell: 'MazeGenerator.Cell') -> bool:
        """Return True if all four walls of the cell are closed."""
        return all(cell.walls.values())

    def blocked(self, grid: list) -> None:
        """Raise ValueError if entry or exit is inside the 42 pattern."""
        if grid[self.entry[1]][self.entry[0]].visited:
            raise ValueError("ENTRY should not be inside the 42 pattern.")
        if grid[self.exit_[1]][self.exit_[0]].visited:
            raise ValueError("EXIT should not be inside the 42 pattern.")

    def close_cell(self, grid: list, x: int, y: int) -> None:
        """Mark a cell as visited to use it as a solid block."""
        cell = grid[y][x]
        cell.visited = True

    def draw_4(self, grid: list, x: int, y: int) -> None:
        """Draw the digit 4 pattern of closed cells at offset (x, y)."""
        coords = [
            (0, 0),         (2, 0),
            (0, 1),         (2, 1),
            (0, 2), (1, 2), (2, 2),
                            (2, 3),
                            (2, 4)
        ]

        for dx, dy in coords:
            self.close_cell(grid, x + dx, y + dy)

    def draw_2(self, grid: list, x: int, y: int) -> None:
        """Draw the digit 2 pattern of closed cells at offset (x, y)."""
        coords = [
            (0, 0), (1, 0), (2, 0),
                            (2, 1),
            (0, 2), (1, 2), (2, 2),
            (0, 3),
            (0, 4), (1, 4), (2, 4)
        ]

        for dx, dy in coords:
            self.close_cell(grid, x + dx, y + dy)

    def place_42_pattern(self, grid: list) -> bool:
        """Place the 42 in the center; raise ValueError if too small."""
        height = self.height
        width = self.width

        pattern_width = 7
        pattern_height = 5

        if width < 9 or height < 7:
            raise ValueError("maze too small for 42 pattern")

        start_x = (width - pattern_width) // 2
        start_y = (height - pattern_height) // 2

        self.draw_4(grid, start_x, start_y)
        self.draw_2(grid, start_x + 4, start_y)

        return True

    def encoded_cell(self, cell: 'MazeGenerator.Cell') -> int:
        """Return the 4-bit integer encoding the closed walls of a cell."""
        value = 0

        for direction, bit in self.wall_bits.items():
            if cell.walls[direction]:
                value += bit
        return value

    def encode_grid(self, grid: list) -> list:
        """Return the grid encoded as a list of hex strings, one per row."""
        lines = []

        for row in grid:
            line = ""
            for cell in row:
                encoded = self.encoded_cell(cell)
                line += format(encoded, "X")
            lines.append(line)
        return lines

    def write_maze(self, file: Any, grid: list) -> None:
        """Write hex-encoded grid rows to an open file object."""
        lines = self.encode_grid(grid)
        for line in lines:
            file.write(line + "\n")

    def write_entry_exit(self, file: Any,
                         entry: tuple, exit_: tuple) -> None:
        """Write entry and exit coordinates to an open file object."""
        file.write(f"{entry[0]}, {entry[1]}\n")
        file.write(f"{exit_[0]}, {exit_[1]}\n")

    def write_output(self, grid: list, path: list) -> None:
        """Write the full maze output file including grid, coords, and path."""
        filename = self.output_file
        entry = self.entry
        exit_ = self.exit_

        with open(filename, "w") as file:
            self.write_maze(file, grid)
            file.write("\n")
            self.write_entry_exit(file, entry, exit_)
            file.write("\n")
            file.write("".join(path) + "\n")

    def can_move(self, grid: list, x: int, y: int, direction: str) -> bool:
        """Return True if moving from (x, y) in direction is not blocked."""
        cell = grid[y][x]

        if cell.walls[direction]:
            return False

        return True

    def bfs_algo(self, grid: list, entry: tuple,
                 exit_: tuple) -> Optional[dict]:
        """Run BFS from entry to exit; return parent map or None if blocked."""
        queue: deque[tuple[int, int]] = deque()
        visited: set[tuple[int, int]] = set()
        parent: dict[tuple[int, int], tuple[tuple[int, int], str]] = {}

        queue.append(entry)
        visited.add(entry)

        while queue:
            x, y = queue.popleft()

            if (x, y) == exit_:
                return parent

            for d in self.directions:
                if self.can_move(grid, x, y, d):
                    dx, dy = self.directions[d]
                    nx, ny = x + dx, y + dy

                    if (nx, ny) not in visited:
                        visited.add((nx, ny))
                        parent[(nx, ny)] = ((x, y), d)
                        queue.append((nx, ny))
        return None

    def reconstruct_path(self, parent: dict, entry: tuple,
                         exit_: tuple) -> list:
        """Rebuild direction list from BFS parent map, entry to exit."""
        path = []
        current = exit_

        while current != entry:
            prev, direction = parent[current]
            path.append(direction)
            current = prev

        path.reverse()
        return path

    def shortest_path(self, grid: list) -> list:
        """Return the shortest direction path from entry to exit via BFS."""
        entry = self.entry
        exit_ = self.exit_
        parent = self.bfs_algo(grid, entry, exit_)

        if parent is None:
            return []
        return self.reconstruct_path(parent, entry, exit_)

    def path_to_coords(self, path: list) -> list:
        """Convert a direction path into a list of (x, y) coordinate tuples."""
        entry = self.entry
        coords = [entry]
        x, y = entry

        for d in path:
            dx, dy = self.directions[d]
            x += dx
            y += dy
            coords.append((x, y))

        return coords

    def break_random_walls(self, grid: list, pro: float = 0.1) -> None:
        """Randomly remove walls at given probability to create loops."""
        for row in grid:
            for cell in row:

                if self.is_fully_closed(cell):
                    continue

                for direction, (dx, dy) in self.directions.items():
                    nx, ny = cell.x + dx, cell.y + dy

                    if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
                        neighbor = grid[ny][nx]

                        if self.is_fully_closed(neighbor):
                            continue

                        if (cell.walls[direction] and
                                random.random() < pro):
                            self.remove_wall(cell, neighbor, direction)
