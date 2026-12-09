"""Interactive maze window for MazeRoute.

This file is an addition to the project.  The terminal menu in main.py keeps
working exactly as before - this window is a second way to look at the maze:

* click a cell to change it: ground -> wall -> water -> ground
* click an algorithm pill at the top to watch it solve the maze
* the four control pills under the maze start, step, finish and reset the
  search, in Arabic, like the rest of the interface
* every expanded cell is numbered in the order it was expanded, the cells
  waiting in the frontier are outlined in gold, and the final path is drawn
  with the same red line the animation uses
"""

import matplotlib.patches as patches
import matplotlib.patheffects as path_effects
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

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
    "AStar": "A* Search",
    "Greedy": "Greedy Best-First Search",
}

# The Arabic control labels are stored already joined and in the order they
# are drawn (Unicode Arabic presentation forms).  matplotlib does not join
# Arabic letters on its own, and this way the window needs no extra package
# and no extra font: DejaVu Sans, which ships with matplotlib, has these forms.
ARABIC = {
    "play": "ﻞﻴﻐﺸﺗ",   # تشغيل
    "step": "ﺓﻮﻄﺧ",   # خطوة
    "run": "ﺔﻳﺎﻬﻨﻠﻟ",   # للنهاية
    "reset": "ﺓﺩﺎﻋﺇ",   # إعادة
    "speed": "ﺔﻋﺮﺴﻟﺍ",   # السرعة
}

# ----------------------------------------------------------------- colors ---
# Three ready palettes.  Change THEME below to switch the whole window.
PALETTES = {
    # the window palette: dark slate teal ground, cyan accent, olive expanded
    # cells with white numbers, teal frontier, blue water, coral goal
    "slate": {
        "background": "#10181a",
        "panel": "#192325",
        "strip": "#203436",
        "strip_edge": "#33555a",
        "surface": "#2a4346",
        "surface_edge": "#40666a",
        "ground": "#2c4436",
        "ground_edge": "#42624d",
        "wall": "#05090b",
        "wall_edge": "#4a6f76",
        "water": "#1d5f8f",
        "water_edge": "#8ccdf0",
        "expanded": "#8f6a1d",
        "number": "#ffffff",
        "number_stroke": "#2b1e06",
        "fringe": "#15907a",
        "fringe_edge": "#3fd0b4",
        "path": "#7cf2e6",
        "text": "#f4faf8",
        "note": "#c2d6d1",
        "accent": "#4fc0c4",
        "start": "#3fd2d8",
        "goal": "#ef6f7a",
        "button": "#35565a",
        "button_hover": "#426b70",
        "button_edge": "#4d757a",
        "algo_idle": "#35565a",
        "algo_hover": "#426b70",
        "algo_edge": "#4d757a",
        "legend_edge": "#7f9a94",
    },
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
        "fringe_edge": "#9bfff0",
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
        "strip": "#12314c",
        "strip_edge": "#2b5476",
        "surface": "#17395a",
        "surface_edge": "#356089",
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
        "fringe_edge": "#ffd88a",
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
        "strip": "#2c241c",
        "strip_edge": "#4f3d2a",
        "surface": "#3a2f24",
        "surface_edge": "#5e4a34",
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
        "fringe_edge": "#a5f3ff",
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
        "strip": "#10314d",
        "strip_edge": "#2a5075",
        "surface": "#163a5c",
        "surface_edge": "#33628c",
    },
}

# a few keys the rounded pills need, filled in for the older palettes
PALETTE_DEFAULTS = {
    "panel": "#0d1520",
    "button_edge": "#2b3f52",
    "algo_edge": "#2b3f52",
    "strip": "#152431",
    "strip_edge": "#2b4457",
    "surface": "#1b3040",
    "surface_edge": "#33536b",
    "fringe_edge": "#6fbfae",
}
for _palette in PALETTES.values():
    for _key, _value in PALETTE_DEFAULTS.items():
        _palette.setdefault(_key, _value)

THEME = "slate"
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
class PillButton:
    """A rounded button drawn straight on the figure.

    matplotlib's own Button is a rectangle inside its own axes, which cannot
    be rounded or placed over the maze, so a pill here is a rounded patch plus
    a text label.  Clicks are matched against the pill rectangle in figure
    coordinates, in InteractiveMazeWindow.on_click.
    """

    def __init__(self, window, label, rect, facecolor, textcolor, edgecolor,
                 fontsize=14, on_click=None):
        self.rect = rect                      # (x, y, width, height)
        self.on_click = on_click
        self.facecolor = facecolor
        self.edgecolor = edgecolor
        self.textcolor = textcolor
        fig = window.fig
        # a rounded corner that is round on screen, not stretched by the figure
        radius = rect[3] * (fig.get_figheight() / fig.get_figwidth()) / 2.0
        self.patch = patches.FancyBboxPatch(
            (rect[0], rect[1]), rect[2], rect[3],
            boxstyle="round,pad=0,rounding_size=%.4f" % radius,
            mutation_aspect=fig.get_figwidth() / fig.get_figheight(),
            transform=fig.transFigure, facecolor=facecolor, edgecolor=edgecolor,
            linewidth=1.3, zorder=20, clip_on=False)
        fig.patches.append(self.patch)
        self.label = fig.text(rect[0] + rect[2] / 2.0, rect[1] + rect[3] / 2.0, label,
                              ha="center", va="center", fontsize=fontsize,
                              color=textcolor, zorder=21)

    def set_colors(self, face, text, edge=None):
        self.facecolor = face
        self.textcolor = text
        if edge is not None:
            self.edgecolor = edge
        self.patch.set_facecolor(face)
        self.patch.set_edgecolor(self.edgecolor)
        self.label.set_color(text)

    def contains(self, fx, fy):
        x, y, w, h = self.rect
        return x <= fx <= x + w and y <= fy <= y + h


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

        # the maze, as large as the window allows, on the left
        self.ax_maze = self.fig.add_axes([0.03, 0.275, 0.44, 0.555])
        self.title = self.fig.text(0.03, 0.852, "", color=COLORS["text"], fontsize=16)

        # comparison table above the legend, on the right
        self.ax_table = self.fig.add_axes([0.52, 0.415, 0.45, 0.425])
        self.ax_legend = self.fig.add_axes([0.52, 0.075, 0.45, 0.27])

        # status line, then the controls, under the maze.  Everything that
        # carries text sits on a surface that is clearly lighter than the page,
        # so no label disappears into the background.
        self._fig_panel([0.030, 0.208, 0.470, 0.048], COLORS["strip"], COLORS["strip_edge"])
        self.status = self.fig.text(0.045, 0.232, "", color=COLORS["text"], fontsize=12,
                                    va="center")

        self.pills = {}
        # left to right: reset, run to end, step, play, so play sits on the right
        # exactly as in the reference window
        controls = [
            ("reset", ARABIC["reset"], 0.086, self.reset_maze),
            ("run", ARABIC["run"], 0.104, self.run_to_end),
            ("step", ARABIC["step"], 0.086, self.step),
            ("play", ARABIC["play"], 0.092, self.play),
        ]
        x = 0.03
        for key, label, width, action in controls:
            self.pills[key] = self.make_pill(label, [x, 0.150, width, 0.058], action,
                                             fontsize=15, facecolor=COLORS["button"],
                                             edgecolor=COLORS["button_edge"])
            x += width + 0.014

        self._fig_panel([0.026, 0.062, 0.298, 0.056], COLORS["strip"], COLORS["strip_edge"])
        speed_ax = self.fig.add_axes([0.036, 0.083, 0.150, 0.026])
        speed_ax.set_facecolor("none")
        self.speed_slider = Slider(speed_ax, "", 1, 20, valinit=8, valstep=1,
                                   color=COLORS["accent"], initcolor="none")
        self.speed_slider.valtext.set_color(COLORS["text"])
        self.speed_slider.valtext.set_fontsize(13)
        self.fig.text(0.222, 0.090, ARABIC["speed"], color=COLORS["text"], fontsize=15,
                      ha="left", va="center")
        self.speed_slider.on_changed(self.on_speed)

        # one pill per algorithm, across the top, right aligned
        self.algo_pills = {}
        x = 0.97
        for name in reversed(ALGORITHMS):
            label = ALGORITHM_LABELS[name]
            width = 0.0069 * len(label) + 0.032
            x -= width
            self.algo_pills[name] = self.make_pill(
                label, [x, 0.900, width, 0.062],
                lambda chosen=name: self.select_algorithm(chosen), fontsize=14)
            x -= 0.012

        self._hover = set()
        self.fig.canvas.mpl_connect("button_press_event", self.on_click)
        self.fig.canvas.mpl_connect("motion_notify_event", self.on_move)

        self.highlight_algorithm()

        try:
            self.timer = self.fig.canvas.new_timer(interval=self.delay_ms())
            self.timer.add_callback(self.on_timer)
        except Exception:
            self.timer = None

    def _fig_panel(self, rect, facecolor, edgecolor, linewidth=1.4, zorder=-1):
        """A rounded panel in figure coordinates, drawn under the text."""
        fig = self.fig
        radius = rect[3] * (fig.get_figheight() / fig.get_figwidth()) / 2.0
        patch = patches.FancyBboxPatch(
            (rect[0], rect[1]), rect[2], rect[3],
            boxstyle="round,pad=0,rounding_size=%.4f" % radius,
            mutation_aspect=fig.get_figwidth() / fig.get_figheight(),
            transform=fig.transFigure, facecolor=facecolor, edgecolor=edgecolor,
            linewidth=linewidth, zorder=zorder, clip_on=False)
        fig.patches.append(patch)
        return patch

    def _ax_panel(self, ax, rect, facecolor, edgecolor, linewidth=1.4, radius=0.02):
        """A rounded panel inside an axes whose limits are 0..1 on both sides."""
        pos = ax.get_position()
        aspect = (pos.width * self.fig.get_figwidth()) / (pos.height * self.fig.get_figheight())
        patch = patches.FancyBboxPatch(
            (rect[0], rect[1]), rect[2], rect[3],
            boxstyle="round,pad=0,rounding_size=%.4f" % radius,
            mutation_aspect=aspect, transform=ax.transAxes,
            facecolor=facecolor, edgecolor=edgecolor, linewidth=linewidth,
            zorder=-2, clip_on=False)
        ax.add_patch(patch)
        return patch

    def make_pill(self, label, rect, action, fontsize=14, facecolor=None, edgecolor=None):
        return PillButton(self, label, rect,
                          facecolor if facecolor is not None else COLORS["algo_idle"],
                          COLORS["text"],
                          edgecolor if edgecolor is not None else COLORS["algo_edge"],
                          fontsize=fontsize, on_click=action)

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
    def all_pills(self):
        return (list(self.algo_pills.values())
                + [self.pills[key] for key in ("play", "step", "run", "reset")])

    def on_click(self, event):
        """Click a pill, or click a cell to cycle ground -> wall -> water -> ground."""
        if event.x is not None and event.y is not None:
            fx, fy = self.fig.transFigure.inverted().transform((event.x, event.y))
            for pill in self.all_pills():
                if pill.contains(fx, fy):
                    if pill.on_click is not None:
                        pill.on_click()
                    self.fig.canvas.draw_idle()
                    return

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

    def on_move(self, event):
        """Light a pill up while the pointer is over it."""
        if event.x is None or event.y is None:
            return
        fx, fy = self.fig.transFigure.inverted().transform((event.x, event.y))
        hovered = {key for key, pill in self.pills.items() if pill.contains(fx, fy)}
        hovered |= {"algo:" + name for name, pill in self.algo_pills.items()
                    if pill.contains(fx, fy)}
        if hovered == self._hover:
            return
        self._hover = hovered

        for key, pill in self.pills.items():
            pill.patch.set_facecolor(COLORS["button_hover"] if key in hovered
                                     else COLORS["button"])
        for name, pill in self.algo_pills.items():
            if name == self.algorithm:
                continue
            pill.patch.set_facecolor(COLORS["algo_hover"] if "algo:" + name in hovered
                                     else COLORS["algo_idle"])
        self.fig.canvas.draw_idle()

    def select_algorithm(self, name):
        """Called when an algorithm name is clicked."""
        if name == self.algorithm:
            return
        self.algorithm = name
        self.stop_timer()
        self.highlight_algorithm()
        self.load_algorithm()

    def highlight_algorithm(self):
        """Paint the selected algorithm pill so it stands out."""
        for name, pill in self.algo_pills.items():
            if name == self.algorithm:
                pill.set_colors(COLORS["accent"], COLORS["background"], COLORS["accent"])
                pill.label.set_fontweight("bold")
            else:
                pill.set_colors(COLORS["algo_idle"], COLORS["text"], COLORS["algo_edge"])
                pill.label.set_fontweight("normal")

        self.fig.canvas.draw_idle()

    def on_speed(self, value):
        if self.timer is not None:
            try:
                self.timer.interval = self.delay_ms()
            except Exception:
                pass

    # ------------------------------------------------------------ drawing ---
    def draw(self):
        self.title.set_text(ALGORITHM_LABELS[self.algorithm] + " on this maze")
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
            # every cell uses the same anchor: the middle of the cell.  The
            # start and goal discs sit in the corner of their cell, so the
            # number never covers them and never leaves its cell.
            tx, ty, size = cell[0] + 0.5, cell[1] + 0.5, 12
            self.ax_maze.text(tx, ty, str(number),
                              ha="center", va="center", fontsize=size, fontweight="bold",
                              color=COLORS["number"], zorder=7,
                              path_effects=[path_effects.withStroke(linewidth=2.0,
                                                                   foreground=COLORS["number_stroke"])])

        # the final path, in the same red line the animation uses
        if self.shown >= len(self.order) and len(self.path) > 1:
            xs = [cell[0] + 0.5 for cell in self.path]
            ys = [cell[1] + 0.5 for cell in self.path]
            self.ax_maze.plot(xs, ys, color=COLORS["path"], linewidth=3.4, alpha=0.95, zorder=6,
                              marker="o", markersize=6, markerfacecolor=COLORS["background"],
                              markeredgecolor=COLORS["path"], markeredgewidth=1.6)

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
            face, edge = COLORS["fringe"], COLORS["fringe_edge"]

        self.ax_maze.add_patch(patches.FancyBboxPatch(
            (x + 0.04, y + 0.04), 0.92, 0.92,
            boxstyle="round,pad=0,rounding_size=0.12",
            facecolor=face, edgecolor=edge,
            linewidth=2.0 if is_fringe else 1.0, zorder=1))

        if is_expanded:
            self.ax_maze.add_patch(patches.FancyBboxPatch(
                (x + 0.04, y + 0.04), 0.92, 0.92,
                boxstyle="round,pad=0,rounding_size=0.12",
                facecolor=COLORS["expanded"], edgecolor="none", alpha=1.0, zorder=2))

        if value == WATER and not is_expanded:
            # a wave mark, so water reads as water until the search reaches it
            self.ax_maze.text(x + 0.5, y + 0.52, "~", ha="center", va="center",
                              fontsize=15, color=COLORS["water_edge"], zorder=3)

    def draw_start_and_goal(self):
        sx, sy = self.maze.start
        gx, gy = self.maze.goal

        # the disc sits in the top-left corner of its cell, so the cell centre
        # stays free for the expansion number, the same anchor every other cell
        self.ax_maze.add_patch(patches.Circle((sx + 0.22, sy + 0.22), 0.16,
                                             facecolor=COLORS["start"], alpha=1.0,
                                             edgecolor=COLORS["background"], linewidth=2, zorder=7))
        self.ax_maze.text(sx + 0.22, sy + 0.22, "S", ha="center", va="center",
                          fontsize=11, fontweight="bold", color=COLORS["background"], zorder=8)

        self.ax_maze.add_patch(patches.Circle((gx + 0.22, gy + 0.22), 0.16,
                                             facecolor=COLORS["goal"], alpha=1.0,
                                             edgecolor=COLORS["background"], linewidth=2, zorder=7))
        self.ax_maze.text(gx + 0.22, gy + 0.22, "G", ha="center", va="center",
                          fontsize=11, fontweight="bold", color=COLORS["background"], zorder=8)

    def draw_legend(self):
        self.ax_legend.clear()
        self.ax_legend.set_axis_off()
        self.ax_legend.set_xlim(0, 1)
        self.ax_legend.set_ylim(0, 1)
        self._ax_panel(self.ax_legend, (0.005, -0.045, 0.99, 1.09),
                       COLORS["surface"], COLORS["surface_edge"], radius=0.035)

        items = [
            (COLORS["ground"], "Ground, cost 1"),
            (COLORS["water"], "Water, cost 5"),
            (COLORS["wall"], "Wall"),
            (COLORS["expanded"], "Expanded, number = order"),
            (COLORS["fringe"], "In the frontier"),
            (COLORS["path"], "Path"),
        ]

        for i, (color, label) in enumerate(items):
            x = 0.035 + (i % 2) * 0.48
            y = 0.73 - (i // 2) * 0.255
            self.ax_legend.add_patch(patches.FancyBboxPatch(
                (x, y), 0.028, 0.165, boxstyle="round,pad=0,rounding_size=0.02",
                facecolor=color, edgecolor=COLORS["note"], linewidth=1.2))
            if label.startswith("Expanded"):
                self.ax_legend.text(x + 0.014, y + 0.082, "7", ha="center", va="center",
                                    fontsize=9, fontweight="bold", color=COLORS["number"])
            self.ax_legend.text(x + 0.042, y + 0.082, label, color=COLORS["text"],
                                fontsize=12.5, va="center")

        self.ax_legend.text(0.035, 0.015,
                            "Click a cell to change it: ground -> wall -> water -> ground",
                            color=COLORS["accent"], fontsize=11.5, va="bottom")

    def draw_table(self):
        self.ax_table.clear()
        self.ax_table.set_axis_off()
        self.ax_table.set_xlim(0, 1)
        self.ax_table.set_ylim(0, 1)
        self._ax_panel(self.ax_table, (0.005, -0.045, 0.99, 1.09),
                       COLORS["surface"], COLORS["surface_edge"], radius=0.022)

        self.ax_table.text(0.03, 0.955, "Comparison on this maze", color=COLORS["text"],
                           fontsize=13.5, fontweight="bold", va="top")

        # the lowest path cost any algorithm reached on this maze
        costs = [r["cost"] for r in self.results.values() if r["found"]]
        lowest_cost = min(costs) if costs else None

        header = "{:<24}{:>9}{:>7}{:>7}{:>10}".format("Algorithm", "Expanded", "Steps",
                                                     "Cost", "Cheapest")
        self.ax_table.text(0.03, 0.875, header, family="monospace", fontsize=11.5,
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

            line = "{:<24}{:>9}{:>7}{:>7}{:>10}".format(
                ALGORITHM_LABELS[name], str(len(result["order"])), steps, cost, cheapest)

            if name == self.algorithm:
                color = COLORS["accent"]
                weight = "bold"
            else:
                color = COLORS["text"]
                weight = "normal"

            self.ax_table.text(0.03, 0.875 - row * 0.090, line, family="monospace",
                               fontsize=11.5, color=color, fontweight=weight, va="top")

        notes = [
            "Expanded = cells popped out of the frontier.",
            "Steps = cells in the path.  Cost = sum of cell costs.",
            "Cheapest = cost equals the lowest cost in the table.",
            "UCS and A* always find a cheapest path; BFS only when",
            "every step costs 1.  DFS, IDS and Greedy are not guaranteed.",
        ]
        for i, note in enumerate(notes):
            self.ax_table.text(0.03, 0.235 - i * 0.046, note, fontsize=10,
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
