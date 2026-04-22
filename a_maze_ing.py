from parsing import get_config
from mazegen import MazeGenerator
from typing import Optional
import random
import time
import sys

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"
COLOR_PATH = "\033[38;2;0;255;0m"


def clear_screen() -> None:
    """Clear the terminal."""
    sys.stdout.write('\033[2J\033[H')
    sys.stdout.flush()


def get_maze(width: int, height: int, entry: tuple[int, int],
             exit_: tuple[int, int], perfect: bool, output_file: str,
             seed: Optional[int] = None) -> MazeGenerator:
    """Create and return a MazeGenerator instance with the given parameters."""
    return MazeGenerator(width, height, entry, exit_,
                         perfect, output_file, seed)


def create_maze(width: int, height: int, entry: tuple, exit_: tuple,
                perfect: bool, output_file: str) -> tuple:
    """Generate a maze and return the generator, grid, and solution coords."""
    maze = get_maze(width, height, entry, exit_, perfect, output_file)
    grid = maze.creat_grid()

    maze.place_42_pattern(grid)
    maze.blocked(grid)
    maze.generate_maze(grid)

    if not perfect:
        maze.break_random_walls(grid)

    path = maze.shortest_path(grid)
    path_coords = maze.path_to_coords(path)
    maze.write_output(grid, path)

    return maze, grid, path_coords


def render_in_ascii(grid: list, maze: MazeGenerator,
                    path_coords: list, entry: tuple,
                    exit_: tuple, color_wall: str = WHITE) -> None:
    """Render the maze as a block grid where walls are solid filled cells."""
    height = len(grid)
    width = len(grid[0])

    rows = 2 * height + 1
    cols = 2 * width + 1

    # 0 = passage, 1 = wall, 2 = path, 3 = entry, 4 = exit, 5 = 42 pattern
    pixel: list = [[1] * cols for _ in range(rows)]

    for y in range(height):
        for x in range(width):
            cell = grid[y][x]
            px, py = 2 * x + 1, 2 * y + 1

            if (x, y) == entry:
                pixel[py][px] = 3
            elif (x, y) == exit_:
                pixel[py][px] = 4
            elif maze.is_fully_closed(cell):
                pixel[py][px] = 5
            elif (x, y) in path_coords:
                pixel[py][px] = 2
            else:
                pixel[py][px] = 0

            if not cell.walls["N"]:
                pixel[py - 1][px] = 0
            if not cell.walls["S"]:
                pixel[py + 1][px] = 0
            if not cell.walls["W"]:
                pixel[py][px - 1] = 0
            if not cell.walls["E"]:
                pixel[py][px + 1] = 0

    # Mark passage pixels between consecutive path cells as path too
    for i in range(len(path_coords) - 1):
        x1, y1 = path_coords[i]
        x2, y2 = path_coords[i + 1]
        mid_px = x1 + x2 + 1
        mid_py = y1 + y2 + 1
        pixel[mid_py][mid_px] = 2

    lines = []
    for row in pixel:
        line = ""
        for p in row:
            if p == 1:
                line += f"{color_wall}██{RESET}"
            elif p == 3:
                line += "🟢"
            elif p == 4:
                line += "🔴"
            elif p == 5:
                line += f"{color_wall}██{RESET}"
            elif p == 2:
                line += f"{COLOR_PATH}██{RESET}"
            else:
                line += "  "
        lines.append(line)

    print('\n'.join(lines))


def print_menu(show_path: bool) -> None:
    """Print the interactive menu showing current path visibility state."""
    path_status = "ON" if show_path else "OFF"
    print(f"\n{WHITE}=== A-Maze-ing ==={RESET}")
    print("1. Regenerate New Maze")
    print(f"2. Show/Hide Solution Path  [{path_status}]")
    print("3. Change Wall Color")
    print("4. Animate Path Finding")
    print("Q. Quit")


def main() -> None:
    """Entry point: parse config, generate maze, run interactive menu."""
    if len(sys.argv) != 2:
        print(f"{RED}Usage: python3 a_maze_ing.py <config_file>{RESET}")
        return

    config_file = sys.argv[1]

    try:
        config = get_config(config_file)
    except Exception as e:
        print(f"{RED}Config Error: {e}{RESET}")
        return

    width: int = config['WIDTH']
    height: int = config['HEIGHT']
    entry: tuple = config['ENTRY']
    exit_: tuple = config['EXIT']
    seed = config['SEED']
    perfect: bool = config['PERFECT']
    output_file: str = config['OUTPUT_FILE']

    if seed is not None:
        random.seed(seed)

    available_colors = [WHITE, YELLOW, GREEN, RED, BLUE, MAGENTA, CYAN]
    current_color_index: int = 0

    try:
        maze, grid, path_coords = create_maze(
            width, height, entry, exit_, perfect, output_file
        )
    except Exception as e:
        print(f"{RED}Error generating maze: {e}{RESET}")
        return

    show_path: bool = False

    while True:
        clear_screen()
        active_color = available_colors[current_color_index]
        displayed_path = path_coords if show_path else []

        render_in_ascii(
            grid, maze, displayed_path, entry, exit_,
            color_wall=active_color
        )

        print_menu(show_path)

        choice = input(
            f"\n{WHITE}Choose (1/2/3/4/Q): {RESET}"
        ).strip().upper()

        if choice == '1':
            try:
                maze, grid, path_coords = create_maze(
                    width, height, entry, exit_, perfect, output_file
                )
                show_path = False
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
                time.sleep(1.5)

        elif choice == '2':
            show_path = not show_path

        elif choice == '3':
            current_color_index = (
                (current_color_index + 1) % len(available_colors)
            )

        elif choice == '4':
            animated_coords: list = []
            for step in path_coords:
                animated_coords.append(step)
                clear_screen()
                render_in_ascii(
                    grid, maze, animated_coords, entry, exit_,
                    color_wall=active_color
                )
                time.sleep(0.15)
            input(f"\n{WHITE}Press Enter to continue...{RESET}")

        elif choice == 'Q':
            print(f"{WHITE}Goodbye!{RESET}")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}Interrupted.{RESET}")
    except Exception as e:
        print(f"{RED}Error: {e}{RESET}")
