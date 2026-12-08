"""Interactive maze window for MazeRoute.

This file is an addition to the project.  The terminal menu in main.py keeps
working exactly as before - this window is a second way to look at the maze:

* click a cell to change it: ground -> wall -> water -> ground
* click an algorithm name to watch it solve the maze
* Play / Step / Run to end / Reset the search with the buttons
* every expanded cell is numbered in the order it was expanded, the cells
  waiting in the frontier are outlined in gold, and the final path is drawn
  with the same red line the animation uses
"""

import matplotlib.patches as patches
import matplotlib.patheffects as path_effects
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider

from maze import Maze

# ---------------------------------------------------------------- terrain ---
GROUND = 0
WALL = 1
WATER = 2

GROUND_COST = 1
WATER_COST = 5

# ------------------------------------------------------------- the maze ---
# The window starts with this 12 columns x 9 rows maze so the cells stay big
# on a projector.  0 = ground, 1 = wall.  Start is the top-left cell and the
# goal is the bottom-right cell.
DEFAULT_GRID = [
    [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
]

WIDTH = len(DEFAULT_GRID[0])
HEIGHT = len(DEFAULT_GRID)

# ------------------------------------------------------------ algorithms ----
ALGORITHMS = ["BFS", "DFS", "IDS", "UCS", "AStar", "Greedy"]

ALGORITHM_LABELS = {
    "BFS": "BFS",
    "DFS": "DFS",
    "IDS": "IDS",
    "UCS": "UCS",
    "AStar": "A*",
    "Greedy": "Greedy Best-First",
}

# ----------------------------------------------------------------- colors ---
# Three ready palettes.  Change THEME below to switch the whole window.
PALETTES = {
    # A - cool and clean: deep navy ground, ice-blue water, teal fringe, coral path
    "cool": {
        "background": "#08182a",
        "ground": "#17384f",
        "ground_edge": "#2b5a7d",
        "wall": "#04080e",
        "wall_edge": "#1d2c3c",
        "water": "#57c7e8",
        "water_edge": "#d8f6ff",
        "expanded": "#e2e8ee",
        "number": "#0a1520",
        "number_stroke": "#e2e8ee",
        "fringe": "#2ee6c5",
        "path": "#ff6f61",
        "text": "#eaf3fb",
        "note": "#9fc0d8",
        "accent": "#2ee6c5",
        "start": "#5ee0a0",
        "goal": "#ffd166",
        "button": "#123253",
        "button_hover": "#1c4a75",
        "algo_idle": "#0f2740",
        "algo_hover": "#17405f",
        "legend_edge": "#9fc0d8",
    },
    # B - warm and high contrast: charcoal ground, petrol-blue water, amber fringe, crimson path
    "warm": {
        "background": "#17130f",
        "ground": "#3b332b",
        "ground_edge": "#5a4d40",
        "wall": "#0a0806",
        "wall_edge": "#2a231c",
        "water": "#1d6f8c",
        "water_edge": "#57b6d6",
        "expanded": "#f4e7d2",
        "number": "#191007",
        "number_stroke": "#f4e7d2",
        "fringe": "#ffb020",
        "path": "#e01b3c",
        "text": "#f6efe6",
        "note": "#c9b8a5",
        "accent": "#ffb020",
        "start": "#7fd18a",
        "goal": "#ffe9b0",
        "button": "#3a2f26",
        "button_hover": "#55443a",
        "algo_idle": "#2a231c",
        "algo_hover": "#3f342a",
        "legend_edge": "#c9b8a5",
    },
    # C - the project navy / blue-grey family pushed harder, with a hot magenta path
    "navy": {
        "background": "#071b2e",
        "ground": "#4f6577",
        "ground_edge": "#71889b",
        "wall": "#0f1824",
        "wall_edge": "#33465c",
        "water": "#3d8bfd",
        "water_edge": "#a5d0ff",
        "expanded": "#dce8f6",
        "number": "#0a1a2b",
        "number_stroke": "#dce8f6",
        "fringe": "#22d3ee",
        "path": "#ff2e88",
        "text": "#e9f1f8",
        "note": "#a8c0d6",
        "accent": "#35b6e8",
        "start": "#5ee0a0",
        "goal": "#ffd166",
        "button": "#14385c",
        "button_hover": "#1d5182",
        "algo_idle": "#0e2b47",
        "algo_hover": "#17436b",
        "legend_edge": "#a8c0d6",
    },
}

THEME = "warm"
COLORS = PALETTES[THEME]


def use_palette(name):
    """Switch the colours of the whole window: cool, warm or navy."""
    global COLORS
    COLORS = PALETTES[name]


def make_default_maze():
    """Build the 12 x 9 maze the window starts with."""
    maze = Maze(width=WIDTH, height=HEIGHT)
    maze.grid = [row[:] for row in DEFAULT_GRID]
    return maze


# ============================================================ maze helpers ==
def cell_cost(value):
    """Cost of stepping on a cell: water is heavier than plain ground."""
    if value == WATER:
        return WATER_COST
    return GROUND_COST


def manhattan(a, b):
    """Distance between two cells, used by A* and by Greedy."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def open_neighbors(maze, cell):
    """Cells you can walk into from cell: walls block, water is walkable."""
    x, y = cell
    result = []
    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < maze.width and 0 <= ny < maze.height:
            if maze.grid[ny][nx] != WALL:
                result.append((nx, ny))
    return result


def rebuild_path(came_from, goal):
    """Walk the parent links backwards to get the path from start to goal."""
    path = []
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = came_from[cell]
    return path[::-1]


# ================================================================= searches ==
def run_search(maze, algorithm):
    """Run one algorithm and record every step of the search.

    Returns a dict with:
      order   - cells in the order they were expanded
      fringe  - after each expansion, the cells waiting in the frontier
      path    - the final path from start to goal ([] when there is none)
      cost    - total cost of that path
      found   - True when the goal was reached
    """
    if algorithm == "IDS":
        return run_ids(maze)

    start = maze.start
    goal = maze.goal

    frontier = [start]
    came_from = {start: None}
    cost_so_far = {start: 0}
    expanded = set()
    order = []
    fringe = []

    while frontier:
        # Choosing the next cell to expand is the only line that makes these
        # algorithms different from each other.
        if algorithm == "BFS":
            index = 0                                        # oldest cell first
        elif algorithm == "DFS":
            index = len(frontier) - 1                        # newest cell first
        elif algorithm == "UCS":
            index = min(range(len(frontier)),
                        key=lambda i: cost_so_far[frontier[i]])
        elif algorithm == "AStar":
            index = min(range(len(frontier)),
                        key=lambda i: cost_so_far[frontier[i]] + manhattan(frontier[i], goal))
        else:                                                # Greedy
            index = min(range(len(frontier)),
                        key=lambda i: manhattan(frontier[i], goal))

        current = frontier.pop(index)

        # graph search: a cell is expanded only once
        if current in expanded:
            continue

        expanded.add(current)
        order.append(current)
        fringe.append(set(came_from) - expanded)

        # goal test when the cell is popped, not when it is generated
        if current == goal:
            return {"order": order, "fringe": fringe,
                    "path": rebuild_path(came_from, goal),
                    "cost": cost_so_far[goal], "found": True}

        for neighbor in open_neighbors(maze, current):
            new_cost = cost_so_far[current] + cell_cost(maze.grid[neighbor[1]][neighbor[0]])

            if algorithm in ("BFS", "DFS", "Greedy"):
                if neighbor in came_from:        # already reached
                    continue
            else:
                if neighbor in cost_so_far and new_cost >= cost_so_far[neighbor]:
                    continue

            cost_so_far[neighbor] = new_cost
            came_from[neighbor] = current
            frontier.append(neighbor)

    return {"order": order, "fringe": fringe, "path": [], "cost": 0, "found": False}


def run_ids(maze):
    """IDS = many depth-limited DFS runs, one for each depth limit."""
    start = maze.start
    goal = maze.goal
    max_depth = maze.width * maze.height
    last = None

    for depth in range(max_depth):
        state = {"order": [], "fringe": [], "expanded": set(),
                 "came_from": {start: None}, "cost_so_far": {start: 0}}
        found = depth_limited_search(maze, start, goal, depth, state)
        last = state

        if found:
            return {"order": state["order"], "fringe": state["fringe"],
                    "path": rebuild_path(state["came_from"], goal),
                    "cost": state["cost_so_far"][goal], "found": True}

    if last is None:
        return {"order": [], "fringe": [], "path": [], "cost": 0, "found": False}
    return {"order": last["order"], "fringe": last["fringe"],
            "path": [], "cost": 0, "found": False}


def depth_limited_search(maze, current, goal, depth, state):
    """One DFS run that is not allowed to go deeper than depth."""
    state["order"].append(current)
    state["fringe"].append(set(state["came_from"]) - state["expanded"])

    if current == goal:
        return True
    if depth == 0:
        return False

    state["expanded"].add(current)

    for neighbor in open_neighbors(maze, current):
        if neighbor in state["expanded"]:
            continue
        state["came_from"][neighbor] = current
        state["cost_so_far"][neighbor] = (state["cost_so_far"][current]
                                          + cell_cost(maze.grid[neighbor[1]][neighbor[0]]))
        if depth_limited_search(maze, neighbor, goal, depth - 1, state):
            return True

    return False


# =================================================================== window ==
class InteractiveMazeWindow:
    """The window: the maze on the left, controls and the table on the right."""

    def __init__(self, maze=None):
        if maze is None:
            maze = make_default_maze()

        self.maze = maze
        self.default_grid = [row[:] for row in maze.grid]

        self.algorithm = "BFS"
        self.results = {}
        self.order = []
        self.fringe = []
        self.path = []
        self.cost = 0
        self.shown = 0
        self.timer = None

        self.build_window()
        self.recompute()

    # ------------------------------------------------------------ layout ---
    def build_window(self):
        use_palette(THEME)
        self.fig = plt.figure(figsize=(17, 10))
        self.fig.patch.set_facecolor(COLORS["background"])
        try:
            self.fig.canvas.manager.set_window_title("MazeRoute - Interactive Search")
        except Exception:
            pass

        self.ax_maze = self.fig.add_axes([0.03, 0.28, 0.60, 0.68])
        self.ax_legend = self.fig.add_axes([0.03, 0.03, 0.60, 0.12])
        self.ax_table = self.fig.add_axes([0.68, 0.05, 0.29, 0.42])

        self.fig.text(0.68, 0.955, "Algorithm", color=COLORS["text"], fontsize=12)

        self.status = self.fig.text(0.03, 0.245, "", color=COLORS["text"], fontsize=11)

        self.play_button = self.make_button([0.03, 0.175, 0.09, 0.05], "Play")
        self.step_button = self.make_button([0.13, 0.175, 0.09, 0.05], "Step")
        self.run_button = self.make_button([0.23, 0.175, 0.12, 0.05], "Run to end")
        self.reset_button = self.make_button([0.36, 0.175, 0.09, 0.05], "Reset")

        speed_ax = self.fig.add_axes([0.50, 0.18, 0.12, 0.03])
        self.speed_slider = Slider(speed_ax, "Speed", 1, 20, valinit=8, valstep=1,
                                   color=COLORS["accent"], initcolor="none")
        self.speed_slider.label.set_color(COLORS["text"])
        self.speed_slider.valtext.set_color(COLORS["text"])

        # one button per algorithm name, the selected one is highlighted
        self.algo_buttons = {}
        for i, name in enumerate(ALGORITHMS):
            rect = [0.68, 0.885 - i * 0.066, 0.29, 0.052]
            axes = self.fig.add_axes(rect)
            button = Button(axes, ALGORITHM_LABELS[name], color=COLORS["algo_idle"],
                            hovercolor=COLORS["algo_hover"])
            button.label.set_fontsize(11)
            button.on_clicked(lambda event, chosen=name: self.select_algorithm(chosen))
            self.algo_buttons[name] = button

        # connections
        self.play_button.on_clicked(lambda event: self.play())
        self.step_button.on_clicked(lambda event: self.step())
        self.run_button.on_clicked(lambda event: self.run_to_end())
        self.reset_button.on_clicked(lambda event: self.reset_maze())
        self.speed_slider.on_changed(self.on_speed)
        self.fig.canvas.mpl_connect("button_press_event", self.on_click)

        self.highlight_algorithm()

        try:
            self.timer = self.fig.canvas.new_timer(interval=self.delay_ms())
            self.timer.add_callback(self.on_timer)
        except Exception:
            self.timer = None

    def make_button(self, rect, text):
        axes = self.fig.add_axes(rect)
        button = Button(axes, text, color=COLORS["button"], hovercolor=COLORS["button_hover"])
        button.label.set_color(COLORS["text"])
        button.label.set_fontsize(10)
        return button

    # ------------------------------------------------------------ running ---
    def recompute(self):
        """Solve the current maze with all six algorithms."""
        self.results = {}
        for name in ALGORITHMS:
            self.results[name] = run_search(self.maze, name)
        self.load_algorithm()

    def load_algorithm(self):
        """Show the selected algorithm from the beginning."""
        result = self.results[self.algorithm]
        self.order = result["order"]
        self.fringe = result["fringe"]
        self.path = result["path"]
        self.cost = result["cost"]
        self.shown = 0
        self.draw()

    def delay_ms(self):
        """Higher speed on the slider means a shorter pause between steps."""
        speed = 8
        if hasattr(self, "speed_slider"):
            speed = self.speed_slider.val
        return max(40, int(1000 / speed))

    def play(self):
        if not self.order:
            return
        if self.shown >= len(self.order):
            self.shown = 0                 # pressing Play again restarts
        if self.timer is not None:
            self.timer.interval = self.delay_ms()
            self.timer.start()

    def step(self):
        if self.shown < len(self.order):
            self.shown += 1
            self.draw()
        if self.shown >= len(self.order):
            self.stop_timer()

    def run_to_end(self):
        self.shown = len(self.order)
        self.stop_timer()
        self.draw()

    def reset_maze(self):
        for y in range(self.maze.height):
            for x in range(self.maze.width):
                self.maze.grid[y][x] = self.default_grid[y][x]
        self.stop_timer()
        self.recompute()

    def stop_timer(self):
        if self.timer is not None:
            self.timer.stop()

    def on_timer(self):
        self.step()

    # ------------------------------------------------------------ events ----
    def on_click(self, event):
        """Click a cell to cycle ground -> wall -> water -> ground."""
        if event.inaxes is not self.ax_maze:
            return
        if event.xdata is None or event.ydata is None:
            return

        x, y = int(event.xdata), int(event.ydata)
        if not (0 <= x < self.maze.width and 0 <= y < self.maze.height):
            return
        if (x, y) == self.maze.start or (x, y) == self.maze.goal:
            return                          # the start and the goal stay as they are

        self.maze.grid[y][x] = (self.maze.grid[y][x] + 1) % 3
        self.stop_timer()
        self.recompute()

    def select_algorithm(self, name):
        """Called when an algorithm name is clicked."""
        if name == self.algorithm:
            return
        self.algorithm = name
        self.stop_timer()
        self.highlight_algorithm()
        self.load_algorithm()

    def highlight_algorithm(self):
        """Paint the selected algorithm name so it stands out."""
        for name, button in self.algo_buttons.items():
            if name == self.algorithm:
                color = COLORS["accent"]
                label_color = COLORS["background"]
                weight = "bold"
            else:
                color = COLORS["algo_idle"]
                label_color = COLORS["text"]
                weight = "normal"

            button.color = color
            button.ax.set_facecolor(color)
            button.label.set_color(label_color)
            button.label.set_fontweight(weight)

        self.fig.canvas.draw_idle()

    def on_speed(self, value):
        if self.timer is not None:
            try:
                self.timer.interval = self.delay_ms()
            except Exception:
                pass

    # ------------------------------------------------------------ drawing ---
    def draw(self):
        self.draw_maze()
        self.status.set_text(self.status_text())
        self.draw_legend()
        self.draw_table()
        self.fig.canvas.draw_idle()

    def draw_maze(self):
        self.ax_maze.clear()
        self.ax_maze.set_facecolor(COLORS["background"])
        self.ax_maze.set_xlim(0, self.maze.width)
        self.ax_maze.set_ylim(self.maze.height, 0)
        self.ax_maze.set_aspect("equal")
        self.ax_maze.set_xticks([])
        self.ax_maze.set_yticks([])
        for spine in self.ax_maze.spines.values():
            spine.set_visible(False)
        self.ax_maze.set_title(ALGORITHM_LABELS[self.algorithm] + " on this maze",
                               color=COLORS["text"], fontsize=13, pad=8)

        expanded_now = self.order[:self.shown]
        expanded_set = set(expanded_now)
        if self.shown > 0:
            fringe_now = self.fringe[self.shown - 1]
        else:
            fringe_now = set()

        for y in range(self.maze.height):
            for x in range(self.maze.width):
                self.draw_cell(x, y, (x, y) in expanded_set, (x, y) in fringe_now)

        # the order each cell was expanded in
        for number, cell in enumerate(expanded_now, start=1):
            # on the start and goal cells the number moves to the corner so it
            # does not cover the S / G label
            if cell == self.maze.start or cell == self.maze.goal:
                dx = -0.30 if cell[0] == self.maze.width - 1 else 0.30
                dy = -0.30 if cell[1] == self.maze.height - 1 else 0.30
                tx, ty, size = cell[0] + dx, cell[1] + dy, 6
            else:
                tx, ty, size = cell[0] + 0.5, cell[1] + 0.5, 7
            self.ax_maze.text(tx, ty, str(number),
                              ha="center", va="center", fontsize=size, fontweight="bold",
                              color=COLORS["number"], zorder=5,
                              path_effects=[path_effects.withStroke(linewidth=1.6,
                                                                   foreground=COLORS["number_stroke"])])

        # the final path, in the same red line the animation uses
        if self.shown >= len(self.order) and len(self.path) > 1:
            xs = [cell[0] + 0.5 for cell in self.path]
            ys = [cell[1] + 0.5 for cell in self.path]
            self.ax_maze.plot(xs, ys, color=COLORS["path"], linewidth=3, alpha=0.9, zorder=6,
                              marker="o", markersize=5, markerfacecolor="white",
                              markeredgecolor=COLORS["path"], markeredgewidth=1.2)

        self.draw_start_and_goal()

    def draw_cell(self, x, y, is_expanded, is_fringe):
        value = self.maze.grid[y][x]

        if value == WALL:
            face, edge = COLORS["wall"], COLORS["wall_edge"]
        elif value == WATER:
            face, edge = COLORS["water"], COLORS["water_edge"]
        else:
            face, edge = COLORS["ground"], COLORS["ground_edge"]

        if is_fringe:
            edge = COLORS["fringe"]

        self.ax_maze.add_patch(patches.FancyBboxPatch(
            (x + 0.04, y + 0.04), 0.92, 0.92,
            boxstyle="round,pad=0,rounding_size=0.12",
            facecolor=face, edgecolor=edge,
            linewidth=2.0 if is_fringe else 1.0, zorder=1))

        if is_expanded:
            self.ax_maze.add_patch(patches.FancyBboxPatch(
                (x + 0.04, y + 0.04), 0.92, 0.92,
                boxstyle="round,pad=0,rounding_size=0.12",
                facecolor=COLORS["expanded"], edgecolor="none", alpha=0.55, zorder=2))

        if value == WATER:
            # two short lines, so water still looks like water after it is expanded
            self.ax_maze.plot([x + 0.24, x + 0.48], [y + 0.40, y + 0.40],
                              color=COLORS["water_edge"], linewidth=2, zorder=3,
                              solid_capstyle="round")
            self.ax_maze.plot([x + 0.52, x + 0.76], [y + 0.62, y + 0.62],
                              color=COLORS["water_edge"], linewidth=2, zorder=3,
                              solid_capstyle="round")

    def draw_start_and_goal(self):
        sx, sy = self.maze.start
        gx, gy = self.maze.goal

        self.ax_maze.add_patch(patches.Circle((sx + 0.5, sy + 0.5), 0.27,
                                             facecolor=COLORS["start"], alpha=0.35,
                                             edgecolor=COLORS["start"], linewidth=2, zorder=7))
        self.ax_maze.text(sx + 0.5, sy + 0.5, "S", ha="center", va="center",
                          fontsize=10, fontweight="bold", color=COLORS["text"], zorder=8,
                          path_effects=[path_effects.withStroke(linewidth=2,
                                                               foreground=COLORS["background"])])

        self.ax_maze.add_patch(patches.Circle((gx + 0.5, gy + 0.5), 0.27,
                                             facecolor=COLORS["goal"], alpha=0.35,
                                             edgecolor=COLORS["goal"], linewidth=2, zorder=7))
        self.ax_maze.text(gx + 0.5, gy + 0.5, "G", ha="center", va="center",
                          fontsize=10, fontweight="bold", color=COLORS["text"], zorder=8,
                          path_effects=[path_effects.withStroke(linewidth=2,
                                                               foreground=COLORS["background"])])

    def draw_legend(self):
        self.ax_legend.clear()
        self.ax_legend.set_axis_off()
        self.ax_legend.set_xlim(0, 1)
        self.ax_legend.set_ylim(0, 1)

        items = [
            (COLORS["ground"], "Ground (cost 1)"),
            (COLORS["water"], "Water (cost 5)"),
            (COLORS["wall"], "Wall"),
            (COLORS["expanded"], "Expanded (number = order)"),
            (COLORS["fringe"], "In the fringe"),
            (COLORS["path"], "Path"),
        ]

        for i, (color, label) in enumerate(items):
            x = 0.01 + (i % 3) * 0.33
            y = 0.62 if i < 3 else 0.28
            self.ax_legend.add_patch(patches.Rectangle((x, y), 0.035, 0.20,
                                                       facecolor=color,
                                                       edgecolor=COLORS["legend_edge"],
                                                       linewidth=0.8))
            if label.startswith("Expanded"):
                self.ax_legend.text(x + 0.0175, y + 0.10, "7", ha="center", va="center",
                                    fontsize=8, fontweight="bold", color=COLORS["background"])
            self.ax_legend.text(x + 0.05, y + 0.10, label, color=COLORS["text"],
                                fontsize=10, va="center")

        self.ax_legend.text(0.01, 0.02,
                            "Click a cell to change it: ground -> wall -> water -> ground",
                            color=COLORS["accent"], fontsize=10, va="bottom")

    def draw_table(self):
        self.ax_table.clear()
        self.ax_table.set_axis_off()
        self.ax_table.set_xlim(0, 1)
        self.ax_table.set_ylim(0, 1)
        self.ax_table.set_title("Comparison on this maze", color=COLORS["text"],
                                fontsize=11, loc="left")

        # the lowest path cost any algorithm reached on this maze
        costs = [r["cost"] for r in self.results.values() if r["found"]]
        lowest_cost = min(costs) if costs else None

        header = "{:<17}{:>9}{:>7}{:>7}{:>10}".format("Algorithm", "Expanded", "Steps",
                                                     "Cost", "Cheapest")
        self.ax_table.text(0, 0.95, header, family="monospace", fontsize=9.5,
                           color=COLORS["accent"], va="top")

        for row, name in enumerate(ALGORITHMS, start=1):
            result = self.results[name]

            if result["found"]:
                steps = str(len(result["path"]))
                cost = str(result["cost"])
                if result["cost"] == lowest_cost:
                    cheapest = "yes"
                else:
                    cheapest = "no"
            else:
                steps = "-"
                cost = "-"
                cheapest = "-"

            line = "{:<17}{:>9}{:>7}{:>7}{:>10}".format(
                ALGORITHM_LABELS[name], str(len(result["order"])), steps, cost, cheapest)

            if name == self.algorithm:
                color = COLORS["accent"]
                weight = "bold"
            else:
                color = COLORS["text"]
                weight = "normal"

            self.ax_table.text(0, 0.95 - row * 0.10, line, family="monospace",
                               fontsize=9.5, color=color, fontweight=weight, va="top")

        notes = [
            "Expanded = cells popped out of the frontier.",
            "Steps = cells in the path.  Cost = sum of cell costs.",
            "Cheapest = cost equals the lowest cost in the table.",
            "UCS and A* always find a cheapest path; BFS only when",
            "every step costs 1.  DFS, IDS and Greedy are not guaranteed.",
        ]
        for i, note in enumerate(notes):
            self.ax_table.text(0, 0.30 - i * 0.062, note, fontsize=8,
                               color=COLORS["note"], va="top")

    def status_text(self):
        total = len(self.order)

        if self.shown < total:
            text = "{} - expanded {} of {} nodes".format(
                ALGORITHM_LABELS[self.algorithm], self.shown, total)
            if self.shown > 0:
                text += " | fringe: {}".format(len(self.fringe[self.shown - 1]))
            return text

        if self.path:
            return ("{} - finished: expanded {} of {} nodes | path {} steps | cost {}"
                    .format(ALGORITHM_LABELS[self.algorithm], total, total,
                            len(self.path), self.cost))

        return "{} - expanded {} nodes | no path found".format(
            ALGORITHM_LABELS[self.algorithm], total)

    def show(self):
        plt.show()


def open_window(maze=None):
    """Open the interactive window (called from the menu in main.py)."""
    window = InteractiveMazeWindow(maze)
    window.show()
    return window


def main():
    open_window()


if __name__ == "__main__":
    main()
