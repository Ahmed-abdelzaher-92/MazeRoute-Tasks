import heapq

class Greedy:
    """Greedy Best-First Search - always expands the node closest to the goal"""

    def __init__(self):
        self.explored_nodes = []

    def heuristic(self, node, goal):
        """Manhattan Distance heuristic"""
        x1, y1 = node
        x2, y2 = goal
        return abs(x1 - x2) + abs(y1 - y2)

    def solve(self, maze):
        start = maze.start
        goal = maze.goal
        grid = maze.grid

        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]

        open_list = []
        counter = 0
        heapq.heappush(
            open_list,
            (self.heuristic(start, goal), counter, start)
        )

        parent = {start: None}
        visited = set([start])
        self.explored_nodes = [start]

        while open_list:
            _, _, current = heapq.heappop(open_list)

            if current == goal:
                path = []
                while current is not None:
                    path.append(current)
                    current = parent[current]
                return path[::-1]

            x, y = current

            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                neighbor = (nx, ny)

                if (
                    0 <= nx < maze.width and
                    0 <= ny < maze.height and
                    grid[ny][nx] == 0 and
                    neighbor not in visited
                ):
                    visited.add(neighbor)
                    parent[neighbor] = current
                    counter += 1
                    heapq.heappush(
                        open_list,
                        (self.heuristic(neighbor, goal), counter, neighbor)
                    )
                    self.explored_nodes.append(neighbor)

        print("[Greedy] No path found")
        return []
