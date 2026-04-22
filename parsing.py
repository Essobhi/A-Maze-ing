import os
from typing import Any

VALID_KEYS = ['WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE',
              'SEED', 'PERFECT']


def parse_config_file(config_file: str) -> dict:
    """Read key=value pairs from config file; ignore comments and blanks."""
    config: dict[str, Any] = {}
    try:
        with open(config_file, 'r') as file:
            lines = file.readlines()
    except FileNotFoundError:
        raise ValueError(f"The file {config_file} does not exist.")
    except PermissionError:
        raise ValueError(f"{config_file} must have read permission.")

    for line_num, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            raise ValueError(f"Format error at line {line_num}: '{line}'")

        parts = line.split('=', 1)
        key = parts[0].strip().upper()
        value = parts[1].strip()

        if key not in VALID_KEYS:
            raise ValueError(f"Invalid key at line {line_num}: '{key}'")
        if key in config:
            raise ValueError(f"Duplicate key at line {line_num}: '{key}'")

        config[key] = value

    REQUIRED_KEYS = {
        'WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT'
    }
    missing = REQUIRED_KEYS.difference(config)
    if missing:
        missing_keys = (", ").join(sorted(missing))
        raise ValueError(f"Missing required keys: {missing_keys}")

    return config


def parse_width_height(config: dict) -> None:
    """Validate and convert WIDTH and HEIGHT to integers."""
    try:
        width = int(config['WIDTH'])
    except ValueError:
        raise ValueError('WIDTH must be numerical.')
    try:
        height = int(config['HEIGHT'])
    except ValueError:
        raise ValueError('HEIGHT must be numerical.')
    if width < 9:
        raise ValueError("WIDTH must be at least 9")
    if height < 7:
        raise ValueError("HEIGHT must be at least 7")
    config['WIDTH'] = width
    config['HEIGHT'] = height


def parse_entry_exit(config: dict) -> None:
    """Validate and convert ENTRY and EXIT to (x, y) tuples in maze bounds."""
    try:
        entry_parts = [p.strip() for p in config['ENTRY'].split(',')]
        if len(entry_parts) != 2:
            raise ValueError("Format error at ENTRY. Use X,Y")
        entry_x, entry_y = int(entry_parts[0]), int(entry_parts[1])

        exit_parts = [p.strip() for p in config['EXIT'].split(',')]
        if len(exit_parts) != 2:
            raise ValueError("Format error at EXIT. Use X,Y")
        exit_x, exit_y = int(exit_parts[0]), int(exit_parts[1])
    except ValueError as e:
        if "int()" in str(e):
            raise ValueError('ENTRY and EXIT must have numerical values')
        raise e

    if entry_x < 0 or entry_y < 0 or exit_x < 0 or exit_y < 0:
        raise ValueError('ENTRY and EXIT coordinates must be positive')
    if entry_x >= config['WIDTH'] or entry_y >= config['HEIGHT']:
        raise ValueError("ENTRY must be within maze bounds")
    if exit_x >= config['WIDTH'] or exit_y >= config['HEIGHT']:
        raise ValueError("EXIT must be within maze bounds")
    if (entry_x, entry_y) == (exit_x, exit_y):
        raise ValueError("ENTRY and EXIT can't be the same")

    config['ENTRY'] = (entry_x, entry_y)
    config['EXIT'] = (exit_x, exit_y)


def parse_file(config: dict) -> None:
    """Validate OUTPUT_FILE path and check write permission."""
    file_name = config['OUTPUT_FILE']

    protected_files = ['Makefile', 'parsing.py', 'pyproject.toml',
                       'a_maze_ing.py']

    if file_name in ['.', '..'] or os.path.isdir(file_name):
        raise ValueError("OUTPUT_FILE must be a file name, not a directory.")

    if file_name in protected_files:
        raise ValueError(f"Cannot overwrite protected file: {file_name}")
    if not file_name:
        file_name = "output_file.txt"

    config['OUTPUT_FILE'] = file_name


def parse_perfect(config: dict) -> None:
    """Validate and convert PERFECT to a boolean value."""
    value = config["PERFECT"].lower()
    if value == "true":
        config["PERFECT"] = True
    elif value == "false":
        config["PERFECT"] = False
    else:
        raise ValueError("PERFECT must be True or False.")


def parse_seed(config: dict) -> None:
    """Validate and convert SEED to int, float, string, or None."""
    value = config.get('SEED')
    if not value or value.lower() == "none":
        config['SEED'] = None
        return
    try:
        config['SEED'] = int(value)
        return
    except ValueError:
        pass
    try:
        config['SEED'] = float(value)
        return
    except ValueError:
        pass
    if isinstance(value, str):
        config['SEED'] = value
        return
    raise ValueError("SEED must be an integer, float, string, or None.")


def get_config(config_file: str) -> dict:
    """Parse and validate the full config file; return a clean config dict."""
    try:
        config = parse_config_file(config_file)
        parse_width_height(config)
        parse_entry_exit(config)
        parse_file(config)
        parse_perfect(config)
        parse_seed(config)
    except ValueError as e:
        raise ValueError(str(e))
    except Exception as e:
        raise ValueError(f"Unexpected error while reading config: {e}")
    return config
