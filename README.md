# MazeRoute

MazeRoute is a Python window that solves a maze with six search algorithms and shows the search while it happens. You edit the maze yourself, pick an algorithm, and watch it expand cells until it reaches the goal. Running all six on the same maze is what makes the comparison fair instead of theoretical.

This repository is public, so anyone with the link can open it.

## What is in the repository

- `interactive_maze.py` - the window: the maze, the six searches, the animation and the comparison table
- `maze.py` - the `Maze` class that holds the grid, its size, and the start and goal cells
- `Requirements.txt` - the one external package, matplotlib
- `MazeRoute-Proposal.pdf` - the project proposal
- this README, which explains what every file does and how to run the project

## The maze

The window starts with a 12 x 9 maze, so the cells stay large on a projector. The start is the top-left cell `(0, 0)` and the goal is the bottom-right cell `(11, 8)`.

Every cell is one of three types:

| Cell | Cost to step on |
| --- | --- |
| Ground | 1 |
| Water | 5 |
| Wall | cannot be entered |

Click any cell to change it: ground, then wall, then water, then ground again. The start cell and the goal cell never change. Every click re-solves all six algorithms on the new maze and redraws the table.

## Algorithms

| Algorithm | How it searches | Cheapest path |
| --- | --- | --- |
| BFS | Expands the oldest cell in the frontier first, a FIFO queue | Yes |
| DFS | Expands the newest cell in the frontier first, a stack | No |
| IDS | Repeats depth-limited DFS, raising the depth limit by one each round up to the number of cells | No |
| UCS | Always expands the cell with the lowest cost so far | Yes |
| A* | Expands the cell with the lowest `f = g + h`, where `h` is the Manhattan distance to the goal | Yes |
| Greedy | Always expands the cell that looks closest to the goal by Manhattan distance, ignoring the cost so far | No |

- **BFS** takes the oldest cell off the frontier, so it reaches the goal in the fewest moves when every step costs the same.
- **DFS** takes the newest cell instead, so it dives as deep as it can and backtracks. It usually reaches the goal quickly but with a long path.
- **IDS** (`run_ids`) runs depth-limited DFS again and again with a deeper limit each time, up to the number of cells in the maze. Each round is a plain DFS, which returns the first goal it reaches rather than the shallowest one, so IDS is not guaranteed to find the shortest path.
- **UCS** keeps the frontier ordered by the cost so far and always expands the cheapest cell. It stays correct when water makes some steps cost more.
- **A\*** adds the Manhattan distance heuristic to the cost so far. It finds a cheapest path while expanding fewer cells than BFS and UCS.
- **Greedy** follows the heuristic alone. It usually expands the fewest cells of all six, but it is not guaranteed to find a cheapest path.

Five of the six algorithms share one search loop in `interactive_maze.py`: BFS, DFS, UCS, A* and Greedy. The only line that differs between them is the line that picks the next cell out of the frontier. IDS has its own depth-limited routine.

## The comparison table

The table sits beside the maze and recalculates on every change:

| Column | Meaning |
| --- | --- |
| Expanded | Cells popped out of the frontier |
| Steps | Cells in the path |
| Cost | Sum of the cell costs along the path |
| Cheapest | yes when that run's cost equals the lowest cost in the table |

"Cheapest" describes this run, not a guarantee. UCS and A* always find a cheapest path, BFS only when every step costs 1, and DFS, IDS and Greedy are not guaranteed to.

## Controls

- **Algorithm pills** across the top: click one to select it. The selected pill is filled in cyan and the search restarts from the beginning with that algorithm.
- **Buttons** under the maze: `Reset`, `Run to end`, `Step` and `Play`. The Speed slider sets the delay between steps. `Reset` also puts the original 12 x 9 maze back.
- **Watching the search**: every expanded cell is filled and numbered in the order it was expanded, the cells waiting in the frontier are outlined, and the final path is drawn as a line. A status line reads like `A* - expanded 18 of 41 nodes`, and ends with the path length and cost.
- **Colours**: the window ships with four palettes. `THEME` near the top of `interactive_maze.py` switches the whole window: `slate` (the default: dark slate ground, olive expanded cells, teal frontier, cyan path), `cool`, `warm` and `navy`.

## Requirements

- Python 3.6 or newer
- matplotlib 3.5.0 or newer

matplotlib is the only external package.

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
python interactive_maze.py
```

Run the command from the repository root. `interactive_maze.py` imports the `Maze` class from `maze.py`, so running it from another folder fails with an import error.

## Project structure

```
MazeRoute-Tasks/
├── interactive_maze.py      The window: editable maze, six searches, step-by-step drawing, comparison table
├── maze.py                  Maze class: width, height, start, goal and the grid
├── Requirements.txt         External packages (matplotlib)
├── .gitignore               Ignores __pycache__, compiled files, .vscode and venv
├── MazeRoute-Proposal.pdf   Project proposal
└── README.md
```

How the two files fit together: `interactive_maze.py` builds a `Maze` with its own 12 x 9 layout and keeps everything else - the six searches, the frontier and expansion-order recording, the table and the drawing. `maze.py` holds only the grid itself and the start and goal cells.

## Notes and limits

- The maze can be edited, but the edits are not saved or loaded. There is no maze file and no random maze.
- IDS is not guaranteed to find the shortest path, because each depth-limited DFS returns the first goal it reaches rather than the shallowest one.
- The table compares expanded cells, steps and cost only. There is no runtime or memory measurement.
- The numbers describe the current maze. A different maze can change how many cells each algorithm expands and which one is cheapest.

## Team

Eight people, one algorithm or analysis each. The team leader is احمد عبدالظاهر (2024021).

| Student ID | Name | Part |
| --- | --- | --- |
| 2024021 | احمد عبدالظاهر حسن احمد حسن | Team leader, Breadth-First Search (BFS) |
| 2024020 | احمد عبدالرحيم حسن عيد رضوان | Depth-First Search (DFS) |
| 2024348 | يوسف خالد فرحات محمد ادريس | Iterative Deepening Search (IDS) |
| 2024587 | يوسف محمد ابراهيم ابراهيم الجمل | Uniform Cost Search (UCS) |
| 2024683 | باهر هشام اليماني سعد جميل | Greedy Best-First Search |
| 2024684 | بدر احمد عبدالوهاب زيدان | the comparison of the algorithms' results in the window's table (expanded cells, steps, cost, and whether a run is the cheapest) |
| 2024506 | محمد تامر محمد كمال كامل ابوالغيط | the drawing and interface: numbering cells in expansion order, colouring the frontier and the path, and the click and button controls |
| 2024177 | عمر حاتم علي علي شاهين | A* (algorithm, code and the Manhattan heuristic) |

## License

This project is for educational purposes.
