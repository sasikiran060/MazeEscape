from typing import Tuple

from maze import Maze

Coord = Tuple[int, int]


class Ghost:
    def __init__(self, x: int, y: int, color, move_delay: float = 0.3) -> None:
        self.x = x
        self.y = y
        self.color = color
        self.move_delay = move_delay
        self.last_move = 0.0

    def move(self, direction: str, maze: Maze) -> None:
        dirs = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
        if direction not in dirs:
            return
        dx, dy = dirs[direction]
        nx, ny = self.x + dx, self.y + dy
        if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
            if not maze.grid[self.x][self.y].walls[direction]:
                self.x, self.y = nx, ny
