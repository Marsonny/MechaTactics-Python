# src/logic/grid.py
import random
from config import GRID_WIDTH, GRID_HEIGHT

class Grid:
    def __init__(self):
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        
        # 0 = Empty Ground, 1 = Obstacle
        # We create a list of lists (rows and columns)
        self.map_data = [[0 for x in range(self.width)] for y in range(self.height)]
        
        self.generate_obstacles()

    def generate_obstacles(self):
        """Randomly places obstacles on the map."""
        for y in range(self.height):
            for x in range(self.width):
                # 15% chance to be an obstacle
                if random.random() < 0.15:
                    self.map_data[y][x] = 1

    def is_walkable(self, x, y):
        """Checks if a specific tile is valid for movement."""
        # Check bounds
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        # Check obstacle
        if self.map_data[y][x] == 1:
            return False
        return True