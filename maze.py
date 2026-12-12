"""The grid the interactive window works on.

Maze holds the size of the grid, the start and goal cells, and the cells
themselves. interactive_maze.py fills the grid with its own 12 x 9 layout and
changes the cells when you click them.
"""


class Maze:
    """A rectangular grid of cells with one start cell and one goal cell."""

    def __init__(self, width=12, height=9):
        self.width = width
        self.height = height
        self.start = (0, 0)
        self.goal = (width - 1, height - 1)
        # 0 = ground. The window replaces this grid with its own layout.
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
