from collections import deque

import pytest

from mazegen.generator import E, N, S, W, MOVE, OPPOSITE, MazeGenerator


def get_reachable_cells(
    maze: MazeGenerator,
    start: tuple[int, int],
) -> set[tuple[int, int]]:
    """Return all cells reachable from start through open passages."""
    reachable = {start}
    queue = deque([start])

    while queue:
        x, y = queue.popleft()

        for direction, (dx, dy) in MOVE.items():
            nx, ny = x + dx, y + dy

            if not (0 <= nx < maze.width and 0 <= ny < maze.height):
                continue

            if maze.grid[y][x] & direction:
                continue

            neighbor = (nx, ny)

            if neighbor not in reachable:
                reachable.add(neighbor)
                queue.append(neighbor)

    return reachable


def get_shortest_distance(
    maze: MazeGenerator,
    start: tuple[int, int],
    end: tuple[int, int],
) -> int | None:
    """Return the shortest distance between two cells using BFS."""
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        (x, y), distance = queue.popleft()

        if (x, y) == end:
            return distance

        for direction, (dx, dy) in MOVE.items():
            nx, ny = x + dx, y + dy

            if not (0 <= nx < maze.width and 0 <= ny < maze.height):
                continue

            if maze.grid[y][x] & direction:
                continue

            neighbor = (nx, ny)

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, distance + 1))

    return None


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (1, 1),
        (2, 3),
        (5, 5),
        (9, 6),
    ],
)
def test_generate_creates_grid_with_correct_dimensions(
    width: int,
    height: int,
) -> None:
    maze = MazeGenerator(width, height, seed=42)
    maze.generate()

    assert len(maze.grid) == height
    assert all(len(row) == width for row in maze.grid)


def test_generate_is_reproducible_with_same_seed() -> None:
    first = MazeGenerator(5, 5, seed=42)
    second = MazeGenerator(5, 5, seed=42)

    first.generate()
    second.generate()

    assert first.grid == second.grid


def test_generated_cells_contain_valid_wall_values() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    for row in maze.grid:
        for cell in row:
            assert 0 <= cell <= 15


def test_walls_are_consistent_between_adjacent_cells() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    for y in range(maze.height):
        for x in range(maze.width):
            for direction, (dx, dy) in MOVE.items():
                nx, ny = x + dx, y + dy

                if not (0 <= nx < maze.width and 0 <= ny < maze.height):
                    continue

                current_wall = bool(maze.grid[y][x] & direction)
                neighbor_wall = bool(maze.grid[ny][nx] & OPPOSITE[direction])

                assert current_wall == neighbor_wall


def test_get_hex_layout_returns_one_hex_string_per_row() -> None:
    maze = MazeGenerator(5, 4, seed=42)
    maze.generate()

    layout = maze.get_hex_layout()

    assert len(layout) == 4
    assert all(len(row) == 5 for row in layout)
    assert all(
        character in "0123456789ABCDEF" for row in layout for character in row
    )


def test_perfect_maze_has_all_non_reserved_cells_reachable() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    reachable = get_reachable_cells(maze, (0, 0))

    assert reachable == maze.visited


def test_perfect_maze_has_unique_path_between_cells() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    reachable = get_reachable_cells(maze, (0, 0))
    edge_count = 0

    for x, y in reachable:
        for direction in (E, S):
            dx, dy = MOVE[direction]
            nx, ny = x + dx, y + dy

            if (
                0 <= nx < maze.width
                and 0 <= ny < maze.height
                and not (maze.grid[y][x] & direction)
            ):
                edge_count += 1

    assert edge_count == len(reachable) - 1


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (1, 1),
        (2, 3),
        (5, 5),
        (9, 6),
    ],
)
def test_generated_maze_keeps_boundary_walls_closed(
    width: int,
    height: int,
) -> None:
    maze = MazeGenerator(width, height, seed=42)
    maze.generate()

    for x in range(width):
        assert maze.grid[0][x] & N
        assert maze.grid[height - 1][x] & S

    for y in range(height):
        assert maze.grid[y][0] & W
        assert maze.grid[y][width - 1] & E


def test_non_perfect_maze_contains_loops() -> None:
    maze = MazeGenerator(5, 5, seed=42, perfect=False)
    maze.generate()

    reachable = get_reachable_cells(maze, (0, 0))
    edge_count = 0

    for x, y in reachable:
        for direction in (E, S):
            dx, dy = MOVE[direction]
            nx, ny = x + dx, y + dy

            if (
                0 <= nx < maze.width
                and 0 <= ny < maze.height
                and not (maze.grid[y][x] & direction)
            ):
                edge_count += 1

    assert reachable == maze.visited
    assert edge_count > len(reachable) - 1


def test_solve_returns_valid_path_between_reachable_cells() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    start = (0, 0)
    end = (4, 4)
    path = maze.solve(start, end)

    directions = {
        "N": N,
        "E": E,
        "S": S,
        "W": W,
    }

    x, y = start

    for step in path:
        direction = directions[step]
        dx, dy = MOVE[direction]

        assert not (maze.grid[y][x] & direction)

        x += dx
        y += dy

        assert 0 <= x < maze.width
        assert 0 <= y < maze.height

    assert (x, y) == end


def test_solve_returns_empty_path_for_unreachable_cell() -> None:
    maze = MazeGenerator(3, 3, seed=42)
    maze.generate()

    # All cells are reachable in this generated maze.
    # Close every passage from the start cell.
    maze.grid[0][0] = 15

    path = maze.solve((0, 0), (2, 2))

    assert path == ""


def test_solve_returns_empty_path_when_start_equals_end() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    assert maze.solve((2, 2), (2, 2)) == ""


def test_solve_returns_shortest_path() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    start = (0, 0)
    end = (4, 4)

    path = maze.solve(start, end)
    expected_distance = get_shortest_distance(maze, start, end)

    assert expected_distance is not None
    assert len(path) == expected_distance


def test_generate_animated_yields_each_cell_once() -> None:
    maze = MazeGenerator(5, 5, seed=42)

    yielded_cells = list(maze.generate_animated())

    assert yielded_cells
    assert len(yielded_cells) == len(set(yielded_cells))
    assert set(yielded_cells) == maze.visited


def test_generate_animated_creates_grid_with_correct_dimensions() -> None:
    maze = MazeGenerator(5, 4, seed=42)

    list(maze.generate_animated())

    assert len(maze.grid) == 4
    assert all(len(row) == 5 for row in maze.grid)


def test_generate_animated_creates_perfect_maze() -> None:
    maze = MazeGenerator(5, 5, seed=42)

    list(maze.generate_animated())

    reachable = get_reachable_cells(maze, (0, 0))
    edge_count = 0

    for x, y in reachable:
        for direction in (E, S):
            dx, dy = MOVE[direction]
            nx, ny = x + dx, y + dy

            if (
                0 <= nx < maze.width
                and 0 <= ny < maze.height
                and not (maze.grid[y][x] & direction)
            ):
                edge_count += 1

    assert reachable == maze.visited
    assert edge_count == len(reachable) - 1


def test_apply_42_pattern_skips_small_maze(
    capsys: pytest.CaptureFixture[str],
) -> None:
    maze = MazeGenerator(9, 10, seed=42)

    maze._apply_42_pattern()

    captured = capsys.readouterr()

    assert "Warning" in captured.out
    assert not maze.visited


def test_apply_42_pattern_reserves_cells() -> None:
    maze = MazeGenerator(10, 10, seed=42)

    maze._apply_42_pattern()

    assert maze.visited
    assert all(
        0 <= x < maze.width and 0 <= y < maze.height for x, y in maze.visited
    )
    assert len(maze.visited) == 20


def test_find_valid_start_returns_preferred_position() -> None:
    maze = MazeGenerator(5, 5)

    result = maze._find_valid_start((2, 3))

    assert result == (2, 3)


def test_find_valid_start_avoids_reserved_position() -> None:
    maze = MazeGenerator(5, 5)
    maze.visited.add((2, 3))

    result = maze._find_valid_start((2, 3))

    assert result != (2, 3)
    assert result not in maze.visited


def test_find_valid_start_falls_back_when_all_cells_reserved() -> None:
    maze = MazeGenerator(2, 2)
    maze.visited = {
        (0, 0),
        (1, 0),
        (0, 1),
        (1, 1),
    }

    result = maze._find_valid_start((0, 0))

    assert result == (0, 0)


def test_remove_extra_walls_creates_additional_passages() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    def count_passages() -> int:
        return sum(
            not (maze.grid[y][x] & direction)
            for y in range(maze.height)
            for x in range(maze.width)
            for direction in (E, S)
            if (
                x + MOVE[direction][0] < maze.width
                and y + MOVE[direction][1] < maze.height
            )
        )

    passages_before = count_passages()

    maze._remove_extra_walls()

    passages_after = count_passages()

    assert passages_after > passages_before


def test_remove_extra_walls_preserves_wall_consistency() -> None:
    maze = MazeGenerator(5, 5, seed=42)
    maze.generate()

    maze._remove_extra_walls()

    for y in range(maze.height):
        for x in range(maze.width):
            for direction, (dx, dy) in MOVE.items():
                nx, ny = x + dx, y + dy

                if not (0 <= nx < maze.width and 0 <= ny < maze.height):
                    continue

                current_wall = bool(maze.grid[y][x] & direction)
                neighbor_wall = bool(maze.grid[ny][nx] & OPPOSITE[direction])

                assert current_wall == neighbor_wall


def test_remove_extra_walls_preserves_reserved_cells() -> None:
    maze = MazeGenerator(10, 10, seed=42)
    maze.generate()

    reserved_cells = {(x, y) for x, y in maze.visited if maze.grid[y][x] == 15}

    assert reserved_cells

    maze._remove_extra_walls()

    for x, y in reserved_cells:
        assert maze.grid[y][x] == 15


def test_validate_no_3x3_area_returns_false_for_open_area() -> None:
    maze = MazeGenerator(3, 3)
    maze.grid = [[0 for _ in range(3)] for _ in range(3)]

    assert maze.validate_no_3x3_area() is False


def test_validate_no_3x3_area_returns_true_for_closed_area() -> None:
    maze = MazeGenerator(3, 3)
    maze.grid = [[15 for _ in range(3)] for _ in range(3)]

    assert maze.validate_no_3x3_area() is True


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (1, 1),
        (2, 3),
        (3, 2),
    ],
)
def test_validate_no_3x3_area_returns_true_for_small_mazes(
    width: int,
    height: int,
) -> None:
    maze = MazeGenerator(width, height)
    maze.grid = [[0 for _ in range(width)] for _ in range(height)]

    assert maze.validate_no_3x3_area() is True


def test_get_hex_layout_converts_wall_values_to_hex() -> None:
    maze = MazeGenerator(4, 2)
    maze.grid = [
        [0, 1, 10, 15],
        [2, 5, 11, 14],
    ]

    assert maze.get_hex_layout() == [
        "01AF",
        "25BE",
    ]


def test_get_hex_layout_returns_empty_list_for_empty_grid() -> None:
    maze = MazeGenerator(5, 5)

    assert maze.get_hex_layout() == []


@pytest.mark.parametrize(
    "start_pos",
    [
        (-1, 0),
        (0, -1),
        (5, 0),
        (0, 5),
    ],
)
def test_find_valid_start_handles_out_of_bounds_positions(
    start_pos: tuple[int, int],
) -> None:
    maze = MazeGenerator(5, 5)

    result = maze._find_valid_start(start_pos)

    assert 0 <= result[0] < maze.width
    assert 0 <= result[1] < maze.height
