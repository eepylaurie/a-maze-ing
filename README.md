*This project has been created as part of the 42 curriculum by ekypraio, lmatthes.*

# A-Maze-ing

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/github/license/eepylaurie/a-maze-ing?color=grey)

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration file, generates a maze using randomized recursive backtracking, exports the result in hexadecimal format, and displays it interactively in the terminal using Python's `curses` library.

The project combines procedural generation, graph traversal, bitmask-based wall representation, and terminal rendering. It also includes a reusable Python package containing the maze-generation and solving logic.

### Features

- **Procedural maze generation:** Randomized recursive backtracking (DFS).
- **42 pattern:** Integrates a hidden 42 pattern into mazes with dimensions of at least 10 × 10 cells.
- **Two generation modes:** Generate perfect mazes or introduce additional passages.
- **Pathfinding:** Breadth-first search (BFS) to find a shortest path.
- **Interactive terminal display:** Regenerate mazes, display the solution path, and switch between color themes.
- **Reproducibility:** Optional seed for repeatable maze generation.
- **Reusable module:** Installable Python package containing the maze generator.

### Technologies

- Python 3.10+
- `curses` for terminal rendering and interaction
- `collections.deque` for BFS traversal
- `setuptools` and `build` for Python package building
- `flake8` and `mypy` for code quality checks

## Instructions

### Installation

Clone the repository:

```bash
git clone https://github.com/eepylaurie/a-maze-ing.git
cd a-maze-ing
```

Install the dependencies:

```bash
make install
```

### Run

Start the application using the default configuration:

```bash
make run
```

Or provide a configuration file directly:

```bash
python3 a_maze_ing.py config.txt
```

The application requires exactly one configuration file as a command-line argument. The generated maze is written to the configured output file before the interactive terminal display starts.

### Development Commands

| Command | Description |
|---|---|
| `make install` | Install project dependencies |
| `make run` | Run the application |
| `make debug` | Start the application with Python's debugger |
| `make lint` | Run Flake8 and Mypy checks |
| `make lint-strict` | Run stricter static checks |
| `make build` | Build the Python package |
| `make clean` | Remove generated files and caches |

### Configuration File

The application reads its settings from a configuration file containing one `KEY=VALUE` pair per line. Empty lines and lines beginning with `#` are ignored.

| Key | Description | Example |
|---|---|---|
| `WIDTH` | Maze width in cells | `WIDTH=20` |
| `HEIGHT` | Maze height in cells | `HEIGHT=15` |
| `ENTRY` | Entry coordinates `(x, y)` | `ENTRY=0,0` |
| `EXIT` | Exit coordinates `(x, y)` | `EXIT=19,14` |
| `OUTPUT_FILE` | Output filename | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Whether to generate a perfect maze | `PERFECT=True` |
| `SEED` | Optional seed for reproducibility | `SEED=42` |

`SEED` is optional. All other listed keys are required. Boolean values for `PERFECT` are interpreted as `True` only when the value is `true` (case-insensitive); other values are interpreted as `False`.

Example configuration:

```ini
WIDTH=20
HEIGHT=15
SEED=42
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
```

### Output File Format

The generated output file follows this structure:

1. **Maze layout:** One row of hexadecimal characters per line.
2. **Separator:** An empty line.
3. **Entry coordinates:** The entry position in `x,y` format.
4. **Exit coordinates:** The exit position in `x,y` format.
5. **Solution path:** A sequence of directions (`N`, `E`, `S`, `W`).

Example structure:

```text
<hexadecimal maze row>
<hexadecimal maze row>
...

<entry_x>,<entry_y>
<exit_x>,<exit_y>
<solution path>
```

### Display and Controls

The terminal interface is built with Python's `curses` library.

| Interaction | Action |
|---|---|
| Arrow keys | Navigate the menu |
| Enter | Select an option |
| Regenerate maze | Generate a new maze |
| Show / Hide path | Display or hide the solution |
| Rotate colors | Switch between the 42, Laurie, and Elef themes |
| Quit | Exit the application |

The solution path is animated cell by cell when displayed.

## Maze Generation Algorithm

### Randomized Recursive Backtracking

The maze is generated using randomized recursive backtracking, also known as recursive depth-first search (DFS).

Starting from a selected cell, the algorithm:

1. Marks the current cell as visited.
2. Randomizes the order of its four possible directions.
3. Visits an unvisited neighboring cell and removes the wall between the two cells.
4. Continues recursively until no unvisited neighbors remain.
5. Backtracks to previous cells until the maze has been generated.

Each cell represents its walls using a four-bit bitmask:

| Direction | Bit value |
|---|---|
| North | `1` |
| East | `2` |
| South | `4` |
| West | `8` |

This representation allows walls to be opened or checked efficiently using bitwise operations.

### Why This Algorithm?

Recursive backtracking was chosen because it is relatively straightforward to implement, produces perfect mazes, and creates long, winding corridors.

It also integrates naturally with the bitmask representation and the reservation of cells used to create the 42 pattern.

### Perfect and Non-Perfect Mazes

The generator supports two modes:

- **Perfect maze (`PERFECT=True`):** Every pair of reachable cells has exactly one path between them.
- **Non-perfect maze (`PERFECT=False`):** Additional walls are removed after generation to introduce loops and alternative routes.

### Pathfinding — Breadth-First Search

The solver uses breadth-first search (BFS) to find a shortest path between the entry and exit.

BFS explores neighboring cells level by level using a queue. Because each movement has the same cost, the first path found to the destination is a shortest path.

The solution is returned as a string containing directional instructions (`N`, `E`, `S`, `W`).

## Reusable Module

The maze-generation logic is also packaged as a standalone Python module.

### Installation

Install the wheel included in the repository:

```bash
pip install ./mazegen_ekypraio_lmatthes-1.0.0-py3-none-any.whl
```

### Usage

```python
from mazegen.generator import MazeGenerator

# Create a generator
generator = MazeGenerator(
    width=20,
    height=15,
    seed=42,
    perfect=True,
)

# Generate a maze
generator.generate(start_pos=(0, 0))

# Access the generated grid
print(generator.grid)

# Get the hexadecimal representation
for row in generator.get_hex_layout():
    print(row)

# Find the shortest path
solution = generator.solve(
    start=(0, 0),
    end=(19, 14),
)

print(solution)
```

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `width` | `int` | — | Maze width in cells |
| `height` | `int` | — | Maze height in cells |
| `seed` | `int` or `None` | `None` | Optional seed for reproducible generation |
| `perfect` | `bool` | `True` | Whether to generate a perfect maze |

### Main Methods

| Method | Return type | Description |
|---|---|---|
| `generate(start_pos)` | `None` | Generate a maze |
| `generate_animated(start_pos)` | `Iterator[tuple[int, int]]` | Generate a maze while yielding carved cell coordinates |
| `solve(start, end)` | `str` | Find a shortest path using BFS |
| `get_hex_layout()` | `list[str]` | Return the maze as hexadecimal strings |
| `validate_no_3x3_area()` | `bool` | Check that the maze contains no fully open 3×3 area |

## Team and Project Management

### Roles

The project was developed collaboratively, with responsibilities divided between the maze-generation logic and the terminal interface.

**ekypraio**
- Maze-generation algorithm (`mazegen/generator.py`)
- Package configuration (`pyproject.toml`)
- Configuration parser (`core/config_parser.py`)
- Output writer (`core/output_writer.py`)

**lmatthes**
- Interactive terminal display (`display/curses_display.py`)
- Application entry point (`a_maze_ing.py`)
- Makefile and dependency configuration

**Shared responsibilities**
- Configuration format and integration
- Code reviews and debugging
- Git workflow and collaboration

### Planning

We started by defining a clear division of responsibilities: one team member focused on the generator, while the other worked on the terminal display.

We worked on separate Git branches and met every other day to discuss progress, explain implementation decisions, review code, and integrate our work.

The original plan stayed largely on track. The main adjustments involved spending more time than expected on the `curses` display and resolving merge conflicts during integration.

### What Worked Well

- The branch-based workflow allowed us to work independently on separate parts of the project.
- Regular meetings helped us communicate progress and discuss implementation decisions.
- Peer reviews helped us identify bugs and inconsistencies.
- The shared bitmask representation made it easier to integrate the generator with the display.

### What Could Be Improved

This was our first experience working with Git branches in a collaborative project. We encountered merge conflicts and push issues during development.

With more experience, we would communicate changes to shared files more explicitly and establish clearer integration agreements before modifying common components.

### Tools Used

| Tool | Purpose |
|---|---|
| VS Code | Code editor |
| Git and GitHub | Version control and collaboration |
| pip and venv | Dependency management |
| flake8 | Code style and linting |
| mypy | Static type checking |
| build | Building the reusable package |

## License

This project is distributed under the MIT License. See [LICENSE.md](LICENSE.md) for details.

## Resources

### References

- [Maze Generation Algorithms](https://mazeprintables.com/blog/maze-generation-algorithms) — Recursive backtracking and perfect maze generation.
- [Depth-First Search — CP-Algorithms](https://cp-algorithms.com/graph/depth-first-search.html) — Graph traversal and DFS.
- [Breadth-First Search — CP-Algorithms](https://cp-algorithms.com/graph/breadth-first-search.html) — BFS and shortest-path search.
- [Bitwise Operations — Python Documentation](https://docs.python.org/3/library/stdtypes.html#bitwise-operations-on-integer-types) — Bitmask representation.
- [collections.deque — Python Documentation](https://docs.python.org/3/library/collections.html#collections.deque) — Queue implementation.
- [Curses Programming with Python](https://docs.python.org/3/howto/curses.html) — Terminal interface and keyboard handling.
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/) — Building and distributing Python packages.
- [Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) — Python package configuration.

### AI Usage

AI tools (ChatGPT, Claude) were used during the project for:

- Creating an initial project plan and defining responsibilities.
- Getting guidance on Git workflows and branch-based collaboration.
- Reviewing implementation details against project requirements.
- Debugging type errors and identifying formatting inconsistencies.

The team reviewed and understood the implementation. The code logic and implementation were written by the team.
