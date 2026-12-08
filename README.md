# MazeRoute

MazeRoute solves a 2D maze with five classical search algorithms and animates each solution, so the algorithms can be compared on the same problem instead of in theory.

The maze is a fixed 20 x 12 grid of walls and free cells. The search starts at the top-left cell `(0, 0)` and ends at the bottom-right cell `(19, 11)`. Every algorithm runs on this same maze, which is what makes the comparison fair. Moves go up, down, left and right, and every move costs the same.

## Algorithms

| Algorithm | How it searches | Shortest path |
| --- | --- | --- |
| BFS | Expands the frontier level by level with a FIFO queue | Yes |
| DFS | Expands the most recently discovered cell first with a stack | No |
| IDS | Repeats depth-limited search, raising the limit by one each round up to the number of cells | Yes |
| UCS | Always expands the cell with the lowest path cost so far | Yes |
| A* | Expands the cell with the lowest `f = g + h`, where `h` is the Manhattan distance to the goal | Yes |

- **BFS** (`algorithms/bfs.py`) reaches the goal in the fewest moves because it visits cells in order of distance from the start.
- **DFS** (`algorithms/dfs.py`) dives as deep as it can and backtracks, so it usually finds a path fast but a long one.
- **IDS** (`algorithms/ids.py`) runs depth-limited search again and again with a deeper limit each time. It keeps DFS's small frontier and still finds the shallowest solution, at the cost of revisiting cells.
- **UCS** (`algorithms/ucs.py`) keeps the frontier sorted by accumulated cost and always expands the cheapest cell. Every step costs 1 in this maze, so it finds the same path as BFS, but the code tracks real path cost, so it stays correct if step costs are ever changed.
- **A\*** (`algorithms/astar.py`) adds the Manhattan distance heuristic to the cost so far. With this heuristic it finds the same shortest path as BFS while expanding fewer cells.

Every solver exposes `solve(maze)`, which returns the path as a list of `(x, y)` cells, or an empty list when the goal cannot be reached, and keeps the cells it expanded in `explored_nodes`.

## Metrics and the comparison table

When `main.py` starts, it runs all five algorithms once, then runs each of them ten more times to average its runtime. After that the program prints a one-line summary per algorithm and opens a menu:

| Option | Action |
| --- | --- |
| 1 - 5 | Animate one algorithm's solution |
| 6 | Animate all five solutions one after another |
| 7 | Animate the solution of the algorithm with the best overall score |
| 8 | Print the full comparison table in the terminal |
| 9 | Exit |

The comparison table has these columns:

| Column | Meaning |
| --- | --- |
| Steps | Number of cells on the path |
| Cost | Number of moves along the path |
| Explored | Number of cells the algorithm expanded |
| Time (ms) | Average of ten runs, measured with `perf_counter_ns` |
| Memory | Estimated from the explored cells using a fixed multiplier per algorithm (BFS x2, DFS x1.5, IDS x1.2, UCS x2.5, A* x3). It is a rough indicator for comparing algorithms, not a real memory measurement |
| Optimal | Marked YES for BFS, UCS and A* |
| Success | 100% when a path was found |

The "best algorithm" view scores each algorithm on five metrics and picks the highest total: shortest path 20 points, fastest run 20, fewest explored cells 15, lowest cost 20, lowest memory estimate 15, and 10 more if the algorithm is marked optimal.

## Visualization

`MazeVisualizer` in `maze.py` draws the maze on a dark background with rounded cells, marks the start and goal, and animates a mouse walking the path to the cheese. The path is drawn as a red line with a fading trail, and the title shows the step count and percentage of the path completed. The animation is built with matplotlib's `FuncAnimation`.

## Requirements

- Python 3.6 or newer
- matplotlib 3.5.0 or newer

matplotlib is the only external package. `collections`, `heapq`, `time`, `sys` and `math` come with Python.

## Installation

```bash
pip install -r Requirements.txt
```

On Windows, if `pip` is not on the path:

```bash
py -m pip install -r Requirements.txt
```

## Running

```bash
python main.py
```

Run the command from the repository root. `main.py` imports `maze` and the `algorithms` package from there, so running it from another folder fails with an import error.

Pick an option from the menu and press Enter. Options 1 to 7 open a matplotlib window; option 8 prints the table in the same terminal, so scroll up if the menu redraws below it.

## Project structure

```
MazeRoute/
├── main.py                      Entry point: runs the algorithms, prints the metrics, drives the menu
├── maze.py                      Maze class (grid, start, goal, neighbours) and MazeVisualizer (drawing and animation)
├── algorithms/
│   ├── __init__.py              Exports the five solver classes
│   ├── bfs.py                   Breadth-First Search
│   ├── dfs.py                   Depth-First Search
│   ├── ids.py                   Iterative Deepening Search (uses its own depth-limited search)
│   ├── ucs.py                   Uniform Cost Search
│   └── astar.py                 A* Search with the Manhattan distance heuristic
├── AI_Search_Project/
│   └── README.md                Earlier copy of this README, kept for reference
├── Requirements.txt             External packages (matplotlib)
├── .gitignore                   Ignores __pycache__, compiled files, .vscode and venv
├── MazeRoute-Proposal.pdf       Project proposal, 10 pages
└── MazeRoute-Presentation.pptx  Slides about the project: overview, problem formulation, algorithms, results, 11 slides
```

How the files fit together: `main.py` builds a `Maze` object, passes it to each solver from `algorithms/`, and hands the returned path to `MazeVisualizer`. The maze grid itself lives in `maze.py`, in `Maze._create_static_maze`, together with the neighbour lookup that DFS, BFS and A* use.

## Notes and limits

- The maze is hardcoded in `maze.py`, so every run solves the same grid. There is no maze file loading and no random generation.
- The memory column is an estimate, not a measurement. It is there to show the relative order of the algorithms.
- On a 20 x 12 maze every algorithm finishes in under 2 ms, so the timing differences are small and can vary between runs.
- The comparison covers one maze. A different maze can change how many cells each algorithm expands.

## License

This project is for educational purposes.
