"""Curses-based graphical terminal display for A-Maze-ing."""

import curses
import time
from typing import Optional

from mazegen.generator import MazeGenerator

N, E, S, W = 1, 2, 4, 8
CELL_W = 2
CELL_H = 1

WALL = 1
CORRIDOR = 2
PATH = 3
ENTRY_COLOR = 4
EXIT_COLOR = 5
PATTERN_COLOR = 6

# Wall colors cycle in this order.
WALL_COLORS = [
    (0, 186, 188),  # Turquoise
    (209, 0, 191),  # Magenta
    (241, 201, 54),  # Yellow
]

# Standard terminal colors used when custom RGB colors are unavailable.
FALLBACK_WALL_COLORS = [
    curses.COLOR_CYAN,
    curses.COLOR_MAGENTA,
    curses.COLOR_YELLOW,
]


def rgb_to_curses(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Convert standard RGB (0-255) to curses RGB scale (0-1000)."""
    return int(r / 255 * 1000), int(g / 255 * 1000), int(b / 255 * 1000)


def init_colors() -> None:
    """Initialize colors for the maze display."""
    curses.start_color()
    curses.use_default_colors()

    if curses.can_change_color():
        curses.init_color(10, *rgb_to_curses(*WALL_COLORS[0]))
        curses.init_color(11, *rgb_to_curses(178, 178, 178))
        curses.init_color(12, *rgb_to_curses(229, 57, 53))
        curses.init_color(13, *rgb_to_curses(67, 160, 71))
        curses.init_color(14, *rgb_to_curses(255, 255, 255))

        curses.init_pair(WALL, 10, 10)
        curses.init_pair(PATH, 11, 11)
        curses.init_pair(ENTRY_COLOR, 12, 12)
        curses.init_pair(EXIT_COLOR, 13, 13)
        curses.init_pair(PATTERN_COLOR, 14, 14)
    else:
        curses.init_pair(
            WALL, FALLBACK_WALL_COLORS[0], FALLBACK_WALL_COLORS[0]
        )
        curses.init_pair(PATH, curses.COLOR_WHITE, curses.COLOR_WHITE)
        curses.init_pair(ENTRY_COLOR, curses.COLOR_RED, curses.COLOR_RED)
        curses.init_pair(EXIT_COLOR, curses.COLOR_GREEN, curses.COLOR_GREEN)
        curses.init_pair(PATTERN_COLOR, curses.COLOR_WHITE, curses.COLOR_WHITE)

    # Keep corridors in the terminal's default colors.
    curses.init_pair(CORRIDOR, -1, -1)


def apply_wall_color(color_index: int) -> None:
    """Change the maze wall color."""
    if curses.can_change_color():
        curses.init_color(
            10,
            *rgb_to_curses(*WALL_COLORS[color_index]),
        )
        curses.init_pair(WALL, 10, 10)
    else:
        color = FALLBACK_WALL_COLORS[color_index]
        curses.init_pair(WALL, color, color)


def draw_overlay(
    stdscr: curses.window,
    x: int,
    y: int,
    color_pair: int,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    """Draw a solid color block over a maze cell.

    Args:
        stdscr: The curses window.
        x: Cell column in maze coordinates.
        y: Cell row in maze coordinates.
        color_pair: The color to fill the block with.
        offset_x: Terminal X offset.
        offset_y: Terminal Y offset.
    """
    row = offset_y + y * (CELL_H + 1) + 1
    col = offset_x + x * (CELL_W + 1) + 1
    pair = curses.color_pair(color_pair)

    try:
        for r in range(CELL_H):
            stdscr.addstr(row + r, col, " " * CELL_W, pair)
    except curses.error:
        pass


def draw_cell(
    stdscr: curses.window,
    x: int,
    y: int,
    cell: int,
    color_pair: int,
    width: int,
    height: int,
    offset_x: int = 0,
    offset_y: int = 0,
    path: Optional[list[tuple[int, int]]] = None,
) -> None:
    """Draw a single maze cell and its surrounding walls.

    Args:
        stdscr: The curses screen object.
        x: Cell column in maze coordinates.
        y: Cell row in maze coordinates.
        cell: Wall bitmask for this cell.
        color_pair: Curses color pair for the cell interior.
        width: Total maze width in cells.
        height: Total maze height in cells.
        offset_x: Horizontal terminal offset for centering.
        offset_y: Vertical terminal offset for centering.
        path: Solution path, used for wall erasing.
    """
    if path is None:
        path = []

    row = offset_y + y * (CELL_H + 1) + 1
    col = offset_x + x * (CELL_W + 1) + 1

    wall_pair = curses.color_pair(WALL)
    cell_pair = curses.color_pair(color_pair)
    corridor_pair = curses.color_pair(CORRIDOR)

    try:
        for r in range(CELL_H):
            stdscr.addstr(row + r, col, " " * CELL_W, cell_pair)

        stdscr.addstr(row - 1, col - 1, " ", wall_pair)

        if cell & N or y == 0:
            stdscr.addstr(row - 1, col, " " * CELL_W, wall_pair)
        else:
            if color_pair == PATH and (x, y - 1) not in path:
                stdscr.addstr(row - 1, col, " " * CELL_W, corridor_pair)
            else:
                stdscr.addstr(row - 1, col, " " * CELL_W, cell_pair)

        if cell & W or x == 0:
            for r in range(CELL_H):
                stdscr.addstr(row + r, col - 1, " ", wall_pair)
        else:
            if color_pair == PATH and (x - 1, y) not in path:
                for r in range(CELL_H):
                    stdscr.addstr(row + r, col - 1, " ", corridor_pair)
            else:
                for r in range(CELL_H):
                    stdscr.addstr(row + r, col - 1, " ", cell_pair)

        if x == width - 1:
            for r in range(CELL_H + 1):
                stdscr.addstr(row + r - 1, col + CELL_W, " ", wall_pair)

        if y == height - 1:
            stdscr.addstr(row + CELL_H, col - 1, " " * (CELL_W + 2), wall_pair)

    except curses.error:
        pass


def draw_maze(
    stdscr: curses.window,
    grid: list[list[int]],
    pattern: set[tuple[int, int]],
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    path: Optional[list[tuple[int, int]]] = None,
    show_path: bool = False,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    """Render the full generated maze.

    Args:
        stdscr: The curses screen object.
        grid: 2D list of wall bitmasks.
        pattern: Coordinates belonging to the 42 pattern.
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).
        path: Coordinates forming the solution path.
        show_path: Whether to display the solution path.
        offset_x: Horizontal terminal offset for centering.
        offset_y: Vertical terminal offset for centering.
    """
    if path is None:
        path = []

    stdscr.clear()

    for y in range(height):
        for x in range(width):
            cell = grid[y][x]

            if show_path and (x, y) in path:
                color = PATH
            elif (x, y) in pattern:
                color = PATTERN_COLOR
            else:
                color = CORRIDOR

            draw_cell(
                stdscr,
                x,
                y,
                cell,
                color,
                width,
                height,
                offset_x,
                offset_y,
                path,
            )

    draw_overlay(stdscr, entry[0], entry[1], ENTRY_COLOR, offset_x, offset_y)
    draw_overlay(stdscr, exit_[0], exit_[1], EXIT_COLOR, offset_x, offset_y)
    stdscr.refresh()


def get_path(
    gen: MazeGenerator,
    entry: tuple[int, int],
    exit_: tuple[int, int],
) -> list[tuple[int, int]]:
    """Convert the solution direction string into cell coordinates.

    Args:
        gen: A MazeGenerator that has already generated a maze.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).

    Returns:
        Coordinates forming the solution path.
    """
    path = [entry]
    x, y = entry

    directions: dict[str, tuple[int, int]] = {
        "N": (0, -1),
        "E": (1, 0),
        "S": (0, 1),
        "W": (-1, 0),
    }

    solution = gen.solve(start=entry, end=exit_)

    for move in solution:
        dx, dy = directions[move]
        x, y = x + dx, y + dy
        path.append((x, y))

    return path


def show_menu(
    stdscr: curses.window,
    show_path: bool,
    width: int,
    height: int,
    offset_x: int = 0,
    offset_y: int = 0,
) -> str:
    """Display the interactive menu.

    Args:
        stdscr: The curses screen object.
        show_path: Current path visibility state.
        width: Maze width in cells.
        height: Maze height in cells.
        offset_x: Horizontal terminal offset for centering.
        offset_y: Vertical terminal offset for centering.

    Returns:
        The selected action.
    """
    options = [
        "Re-generate maze",
        "Show path" if not show_path else "Hide path",
        "Change wall color",
        "Quit",
    ]
    actions = ["regenerate", "path", "wall_color", "quit"]
    selected = 0

    _, screen_w = stdscr.getmaxyx()
    maze_bottom = offset_y + height * (CELL_H + 1) + 1
    menu_start_row = maze_bottom + 2
    maze_width_cols = width * (CELL_W + 1) + 1
    center_col = offset_x + maze_width_cols // 2

    while True:
        for i in range(len(options)):
            try:
                stdscr.addstr(menu_start_row + i, 0, " " * screen_w)
            except curses.error:
                pass

        max_len = max(len(option) for option in options) + 6

        for i, option in enumerate(options):
            col = center_col - max_len // 2

            try:
                if i == selected:
                    stdscr.addstr(
                        menu_start_row + i,
                        col,
                        f" > {option} ",
                        curses.A_BOLD,
                    )
                else:
                    stdscr.addstr(
                        menu_start_row + i,
                        col,
                        f"   {option} ",
                    )
            except curses.error:
                pass

        stdscr.refresh()
        key = stdscr.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)
        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)
        elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
            return actions[selected]


def animate_path(
    stdscr: curses.window,
    grid: list[list[int]],
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    path: list[tuple[int, int]],
    delay: float = 0.02,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    """Animate the solution path cell by cell.

    Args:
        stdscr: The curses screen object.
        grid: 2D list of wall bitmasks.
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).
        path: Coordinates forming the solution path.
        delay: Time between drawing each cell.
        offset_x: Horizontal terminal offset for centering.
        offset_y: Vertical terminal offset for centering.
    """
    for x, y in path:
        draw_cell(
            stdscr,
            x,
            y,
            grid[y][x],
            PATH,
            width,
            height,
            offset_x,
            offset_y,
            path,
        )

        draw_overlay(
            stdscr, entry[0], entry[1], ENTRY_COLOR, offset_x, offset_y
        )
        draw_overlay(
            stdscr, exit_[0], exit_[1], EXIT_COLOR, offset_x, offset_y
        )

        stdscr.refresh()
        time.sleep(delay)


def animate_generation(
    stdscr: curses.window,
    gen: MazeGenerator,
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    delay: float = 0.005,
    offset_x: int = 0,
    offset_y: int = 0,
) -> None:
    """Animate the maze being carved step by step.

    Args:
        stdscr: The curses screen object.
        gen: MazeGenerator instance to generate and animate.
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).
        delay: Time between each carved cell.
        offset_x: Horizontal terminal offset for centering.
        offset_y: Vertical terminal offset for centering.
    """
    stdscr.clear()

    for y in range(height):
        for x in range(width):
            color = PATTERN_COLOR if (x, y) in gen.pattern else CORRIDOR

            draw_cell(
                stdscr,
                x,
                y,
                gen.grid[y][x],
                color,
                width,
                height,
                offset_x,
                offset_y,
            )

    draw_overlay(stdscr, entry[0], entry[1], ENTRY_COLOR, offset_x, offset_y)
    draw_overlay(stdscr, exit_[0], exit_[1], EXIT_COLOR, offset_x, offset_y)
    stdscr.refresh()

    for x, y in gen.generate_animated(start_pos=entry):
        color = PATTERN_COLOR if (x, y) in gen.pattern else CORRIDOR

        draw_cell(
            stdscr,
            x,
            y,
            gen.grid[y][x],
            color,
            width,
            height,
            offset_x,
            offset_y,
        )

        draw_overlay(
            stdscr, entry[0], entry[1], ENTRY_COLOR, offset_x, offset_y
        )
        draw_overlay(
            stdscr, exit_[0], exit_[1], EXIT_COLOR, offset_x, offset_y
        )

        stdscr.refresh()
        time.sleep(delay)


def _main(
    stdscr: curses.window,
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    seed: Optional[int] = None,
) -> None:
    """Run the main curses display loop.

    Args:
        stdscr: The curses screen object.
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).
        seed: Optional seed for reproducible generation.
    """
    init_colors()

    try:
        curses.curs_set(0)
    except curses.error:
        pass

    stdscr.keypad(True)

    wall_color_index = 0

    if seed is None:
        seed = 42

    show_path = False
    gen = MazeGenerator(width=width, height=height, seed=seed)

    screen_h, screen_w = stdscr.getmaxyx()
    maze_w = width * (CELL_W + 1) + 2
    maze_h = height * (CELL_H + 1) + 2
    menu_h = 6

    offset_x = max(0, (screen_w - maze_w) // 2)
    offset_y = max(0, (screen_h - (maze_h + menu_h)) // 2)

    gen.generate(start_pos=entry)

    path = get_path(gen, entry, exit_)

    while True:
        screen_h, screen_w = stdscr.getmaxyx()
        maze_w = width * (CELL_W + 1) + 2
        maze_h = height * (CELL_H + 1) + 2
        menu_h = 6

        offset_x = max(0, (screen_w - maze_w) // 2)
        offset_y = max(0, (screen_h - (maze_h + menu_h)) // 2)

        draw_maze(
            stdscr,
            gen.grid,
            gen.pattern,
            width,
            height,
            entry,
            exit_,
            path,
            show_path,
            offset_x,
            offset_y,
        )

        action = show_menu(
            stdscr, show_path, width, height, offset_x, offset_y
        )

        if action == "quit":
            break

        elif action == "regenerate":
            seed += 1
            gen = MazeGenerator(width=width, height=height, seed=seed)
            gen.generate(start_pos=entry)
            path = get_path(gen, entry, exit_)

        elif action == "path":
            show_path = not show_path

        elif action == "wall_color":
            wall_color_index = (wall_color_index + 1) % len(WALL_COLORS)
            apply_wall_color(wall_color_index)


def run(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    seed: Optional[int] = None,
) -> None:
    """Start the curses maze display."""
    curses.wrapper(
        lambda stdscr: _main(stdscr, width, height, entry, exit_, seed)
    )


if __name__ == "__main__":
    run(width=20, height=15, entry=(0, 0), exit_=(19, 14))
