# ---------- GRID HELPERS ----------


DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def find_cell(grid, symbol):
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == symbol:
                return (r, c)
    return None


def manhattan(state, exit_cell, lowest):
    # lowest = the cheapest cell cost, keeps the heuristic admissible
    return (abs(state[0] - exit_cell[0]) + abs(state[1] - exit_cell[1])) * lowest
