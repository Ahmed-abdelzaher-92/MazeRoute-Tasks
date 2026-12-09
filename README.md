# MazeRoute

MazeRoute solves a 2D maze with six classical search algorithms, animates each solution, and lets you edit the maze yourself and watch the search expand step by step. Running every algorithm on the same maze is what makes the comparison fair instead of theoretical.

This repository is public, so anyone with the link can open it. It holds the complete source code and the presentation slides.

## What is in the repository

- the full Python source of the project - see **Running** below
- `MazeRoute-Presentation.pptx` - the discussion slides (11 slides)
- `MazeRoute-Proposal.pdf` - the project proposal (10 pages)
- this README, which explains what every file does and how to run the project

## The mazes

The terminal program solves a fixed 20 x 12 grid of walls and free cells. The search starts at the top-left cell `(0, 0)` and ends at the bottom-right cell `(19, 11)`. Every algorithm runs on this same maze, and every move costs 1.

The interactive window has its own fixed 12 x 9 maze, with the start at the top-left cell and the goal at the bottom-right cell, so the cells stay large on a projector. In that window a cell can also be water: plain ground costs 1 to step on and water costs 5.

## Algorithms

| Algorithm | How it searches | Shortest path |
| --- | --- | --- |
| BFS | Expands the frontier level by level with a FIFO queue | Yes |
| DFS | Expands the most recently discovered cell first with a stack | No |
| IDS | Repeats depth-limited search, raising the limit by one each round up to the number of cells | No, in this implementation |
| UCS | Always expands the cell with the lowest path cost so far | Yes |
| A* | Expands the cell with the lowest `f = g + h`, where `h` is the Manhattan distance to the goal | Yes |
| Greedy | Always expands the cell that looks closest to the goal by Manhattan distance, ignoring the cost so far | No |

- **BFS** (`algorithms/bfs.py`) reaches the goal in the fewest moves because it visits cells in order of distance from the start.
- **DFS** (`algorithms/dfs.py`) dives as deep as it can and backtracks, so it usually finds a path fast but a long one.
- **IDS** (`algorithms/ids.py`) runs depth-limited search again and again with a deeper limit each time. It keeps DFS's small frontier, but it shares one visited set across the whole run, so a cell reached by one branch is not explored again from another and the first solution found inside a limit is not always the shallowest. It also re-expands the top of the tree every round, which makes it the slowest of the six here.
- **UCS** (`algorithms/ucs.py`) keeps the frontier sorted by accumulated cost and always expands the cheapest cell. Every step costs 1 in the terminal maze, so it finds the same path as BFS, but the code tracks real path cost, so it stays correct when step costs differ.
- **A\*** (`algorithms/astar.py`) adds the Manhattan distance heuristic to the cost so far. With this heuristic it finds the same shortest path as BFS while expanding fewer cells.
- **Greedy** (`algorithms/greedy.py`) only follows the heuristic. It usually expands far fewer cells than the others, but it is not guaranteed to find the cheapest path.

Every solver exposes `solve(maze)`, which returns the path as a list of `(x, y)` cells, or an empty list when the goal cannot be reached, and keeps the cells it expanded in `explored_nodes`.

## Metrics and the comparison table

When `main.py` starts, it runs all six algorithms once, then runs each of them ten more times to average its runtime. After that the program prints a one-line summary per algorithm and opens a menu:

| Option | Action |
| --- | --- |
| 1 - 6 | Animate one algorithm's solution |
| 7 | Animate all six solutions one after another |
| 8 | Animate the solution of the algorithm with the best overall score |
| 9 | Print the full comparison table in the terminal |
| 10 | Open the interactive maze window |
| 11 | Exit |

The comparison table has these columns:

| Column | Meaning |
| --- | --- |
| Steps | Number of cells on the path |
| Cost | Number of moves along the path |
| Explored | Number of cells the algorithm expanded |
| Time (ms) | Average of ten runs, measured with `perf_counter_ns` |
| Memory | Estimated from the explored cells using a fixed multiplier per algorithm (BFS x2, DFS x1.5, IDS x1.2, UCS x2.5, A* x3, Greedy x2). It is a rough indicator for comparing algorithms, not a real memory measurement |
| Optimal | Marked YES for BFS, UCS and A*. IDS is marked NO: it shares one visited set across a whole run, so it can return a longer path even when every step costs the same |
| Success | 100% when a path was found |

The "best algorithm" view scores each algorithm on five metrics and picks the highest total: shortest path 20 points, fastest run 20, fewest explored cells 15, lowest cost 20, lowest memory estimate 15, and 10 more if the algorithm is marked optimal.

## The interactive maze window

Option 10 opens a matplotlib window: the maze and the search fill the left side, the four control buttons sit under it, and the comparison table and the legend fill the right. It is an addition to the terminal program: the menu and the animations above work exactly as before.

- **Editing the maze.** Click any cell to change it: ground, then wall, then water, then ground again. The start cell and the goal cell do not change. Every click re-solves all six algorithms on the new maze and redraws the table.
- **Running a search.** The four buttons under the grid are labelled in Arabic: تشغيل (play), خطوة (step), للنهاية (run to end) and إعادة (reset), and the السرعة (speed) slider sets the delay between steps. Reset also puts the 12 x 9 maze back.
- **Choosing an algorithm.** The six algorithm pills sit across the top; click one to select it. The selected pill is filled in cyan, and the search restarts from the beginning with that algorithm.
- **Watching the search.** Every expanded cell is filled in olive and numbered in the order it was expanded, the cells waiting in the frontier are filled in teal, and the final path is drawn as a cyan line. A status line reads like `A* - expanded 18 of 41 nodes`, and ends with the path length and cost.
- **The table.** Expanded, Steps, Cost and Cheapest for all six algorithms on the current maze. "Cheapest" means that run's cost equals the lowest cost in the table; it describes this run, not a guarantee. UCS and A* always find a cheapest path, BFS only when every step costs 1, and DFS, IDS and Greedy are not guaranteed to.
- **Colours.** The window ships with four palettes - `slate` (the default: dark slate teal, cyan accent, olive expanded cells), `cool`, `warm` and `navy`. Change `THEME` near the top of `interactive_maze.py` to switch the whole window.

The window also runs on its own:

```bash
python interactive_maze.py
```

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

Run the command from the repository root. `main.py` imports `maze`, `interactive_maze` and the `algorithms` package from there, so running it from another folder fails with an import error.

Pick an option from the menu and press Enter. Options 1 to 8 open a matplotlib window; option 9 prints the table in the same terminal, so scroll up if the menu redraws below it; option 10 opens the interactive window.

## Project structure

```
MazeRoute-Tasks/
├── main.py                      Entry point: runs the algorithms, prints the metrics, drives the menu
├── maze.py                      Maze class (grid, start, goal, neighbours) and MazeVisualizer (drawing and animation)
├── interactive_maze.py          Interactive window: editable maze, step-by-step search, six algorithms, comparison table
├── algorithms/
│   ├── __init__.py              Exports the six solver classes
│   ├── bfs.py                   Breadth-First Search
│   ├── dfs.py                   Depth-First Search
│   ├── ids.py                   Iterative Deepening Search (uses its own depth-limited search)
│   ├── ucs.py                   Uniform Cost Search
│   ├── astar.py                 A* Search with the Manhattan distance heuristic
│   └── greedy.py                Greedy Best-First Search with the same Manhattan distance heuristic
├── Requirements.txt             External packages (matplotlib)
├── .gitignore                   Ignores __pycache__, compiled files, .vscode and venv
├── MazeRoute-Proposal.pdf       Project proposal, 10 pages
└── MazeRoute-Presentation.pptx  Slides about the project: overview, problem formulation, algorithms, results, 11 slides
```

How the files fit together: `main.py` builds a `Maze` object, passes it to each solver from `algorithms/`, and hands the returned path to `MazeVisualizer`. The maze grid itself lives in `maze.py`, in `Maze._create_static_maze`, together with the neighbour lookup that DFS, BFS and A* use. `interactive_maze.py` keeps its own 12 x 9 grid, its own search loop that records the expansion order and the frontier, and the drawing code for the window; it imports `Maze` from `maze.py` and nothing else from the project.

## Notes and limits

- Both mazes are hardcoded, so every run solves the same grids. There is no maze file loading and no random generation.
- The terminal program and the interactive window use different mazes, so their numbers are not meant to be compared with each other.
- The memory column is an estimate, not a measurement. It is there to show the relative order of the algorithms.
- On these small mazes every algorithm finishes in under a few milliseconds, so the timing differences are small and can vary between runs.
- The comparison covers one maze at a time. A different maze can change how many cells each algorithm expands.

## Team

Eight people, one algorithm or analysis each. The team leader is احمد عبدالظاهر (2024021).

| Student ID | Name | Part |
| --- | --- | --- |
| 2024021 | احمد عبدالظاهر حسين احمد حسن | Team leader, Breadth-First Search (BFS) |
| 2024020 | احمد عبدالرحيم حسن عيد رضوان | Depth-First Search (DFS) |
| 2024348 | يوسف خالد فرحات محمد ادريس | Iterative Deepening Search (IDS) |
| 2024587 | يوسف محمد ابراهيم ابراهيم الجمل | Uniform Cost Search (UCS) |
| 2024683 | باهر هشام اليماني سعد جميل | Greedy Best-First Search |
| 2024684 | بدر احمد عبدالوهاب زيدان | Quality comparison |
| 2024506 | محمد تامر محمد كمال كامل ابوالغيط | Performance comparison |
| 2024177 | عمر حاتم علي علي شاهين | A* (algorithm, code and the Manhattan heuristic) |

## License

This project is for educational purposes.
