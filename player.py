# player.py
# Player entity and movement constrained by maze walls

from dataclasses import dataclass

@dataclass
class Player:
    x: int
    y: int

    def move(self, maze, direction):
        # Only move if there is no wall in that direction
        cell = maze.grid[self.x][self.y]
        if cell.walls[direction]:
            return  # blocked
        dx, dy = 0, 0
        if direction == 'N':
            dy = -1
        elif direction == 'S':
            dy = 1
        elif direction == 'E':
            dx = 1
        elif direction == 'W':
            dx = -1
        nx, ny = self.x + dx, self.y + dy
        if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
            self.x, self.y = nx, ny
