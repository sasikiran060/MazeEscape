# maze.py
# Maze generator + AI mutation helpers

import random

# ----- Cell -----
class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {"N": True, "S": True, "E": True, "W": True}
        self.visited = False

    def neighbor_coords(self, direction):
        if direction == "N": return self.x, self.y - 1
        if direction == "S": return self.x, self.y + 1
        if direction == "E": return self.x + 1, self.y
        if direction == "W": return self.x - 1, self.y

# ----- Maze -----
class Maze:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.grid = [[Cell(x, y) for y in range(rows)] for x in range(cols)]

    def generate(self, start=(0, 0)):
        """DFS backtracking maze generation."""
        stack = [start]
        sx, sy = start
        self.grid[sx][sy].visited = True

        while stack:
            x, y = stack[-1]
            cell = self.grid[x][y]

            neighbors = []
            for d, (nx, ny) in {
                "N": (x, y - 1),
                "S": (x, y + 1),
                "E": (x + 1, y),
                "W": (x - 1, y),
            }.items():
                if 0 <= nx < self.cols and 0 <= ny < self.rows and not self.grid[nx][ny].visited:
                    neighbors.append((d, nx, ny))

            if neighbors:
                d, nx, ny = random.choice(neighbors)
                opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[d]
                cell.walls[d] = False
                self.grid[nx][ny].walls[opp] = False
                self.grid[nx][ny].visited = True
                stack.append((nx, ny))
            else:
                stack.pop()

# ----- AI helpers -----
def toggle_random_wall(maze):
    """Toggle (open/close) a random wall between two adjacent cells."""
    x = random.randrange(maze.cols)
    y = random.randrange(maze.rows)
    cell = maze.grid[x][y]
    dirs = list(cell.walls.keys())
    if not dirs:
        return None
    d = random.choice(dirs)
    nx, ny = cell.neighbor_coords(d)
    if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
        cell.walls[d] = not cell.walls[d]
        opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[d]
        maze.grid[nx][ny].walls[opp] = cell.walls[d]
        return (x, y, d)
    return None

def open_random_wall(maze):
    """Open a random closed wall somewhere."""
    x = random.randrange(maze.cols)
    y = random.randrange(maze.rows)
    cell = maze.grid[x][y]
    closed = [d for d, w in cell.walls.items() if w]
    if not closed:
        return None
    d = random.choice(closed)
    nx, ny = cell.neighbor_coords(d)
    if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
        cell.walls[d] = False
        opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[d]
        maze.grid[nx][ny].walls[opp] = False
        return (x, y, d)
    return None

def place_special_cells(cols, rows, start=(0, 0), exit_pos=None):
    """Random trap/bonus cell sets, avoiding start/exit."""
    total = cols * rows
    n_traps = max(1, int(total / 45))
    n_bonus = max(1, int(total / 45))

    forbidden = {start}
    if exit_pos:
        forbidden.add(exit_pos)

    cells = [(x, y) for x in range(cols) for y in range(rows) if (x, y) not in forbidden]
    random.shuffle(cells)
    traps = set(cells[:n_traps])
    bonuses = set(cells[n_traps:n_traps + n_bonus])
    return traps, bonuses
