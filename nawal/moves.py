# ---------- COSTS AND LEGAL MOVES ----------

from core.grid_utils import DIRECTIONS


def step_cost(cell, costs):
    if cell in "abc":
        return costs["key"]
    if cell in "ABC":
        return costs["door"]
    if cell in costs:
        return costs[cell]
    return costs["."]


def get_moves(grid, state, costs):
    # state = (row, col, keys)
    row, col, keys = state
    moves = []

    for dr, dc in DIRECTIONS:
        nr = row + dr
        nc = col + dc

        # outside the grid
        if nr < 0 or nr >= len(grid) or nc < 0 or nc >= len(grid[0]):
            continue

        cell = grid[nr][nc]

        # wall
        if cell == "#":
            continue

        # locked door and we dont have the key
        if cell in "ABC" and cell.lower() not in keys:
            continue

        new_keys = keys
        if cell in "abc":
            new_keys = keys | frozenset([cell])

        moves.append(((nr, nc, new_keys), step_cost(cell, costs)))

    return moves
