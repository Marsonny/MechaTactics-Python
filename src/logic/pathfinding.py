# src/logic/pathfinding.py
from collections import deque

def get_valid_moves(grid, mech, other_mechs=[]):
    """
    now accepts 'other_mechs': a list of Mech objects to treat as obstacles.
    """
    start_x, start_y = mech.x, mech.y
    move_range = mech.legs.move_range
    
    # Create a set of occupied coordinates for fast lookup
    occupied = set((m.x, m.y) for m in other_mechs if m.current_hp > 0)
    
    queue = deque([(start_x, start_y, 0)])
    reachable = {}
    visited = set()
    visited.add((start_x, start_y))

    while queue:
        cx, cy, dist = queue.popleft()

        if dist >= move_range:
            continue

        # Neighbors
        neighbors = [(cx, cy-1), (cx, cy+1), (cx-1, cy), (cx+1, cy)]

        for nx, ny in neighbors:
            if (nx, ny) in visited:
                continue

            # 1. Check Grid Boundaries & Walls
            if not grid.is_walkable(nx, ny):
                continue
            
            # 2. Check Unit Collision (NEW)
            if (nx, ny) in occupied:
                continue

            new_dist = dist + 1
            energy_cost = mech.calculate_movement_cost(new_dist)

            if energy_cost <= mech.current_energy:
                visited.add((nx, ny))
                reachable[(nx, ny)] = energy_cost
                queue.append((nx, ny, new_dist))

    return reachable