# ---------- FITNESS (walk one chromosome through the room and score it) ----------
# a chromosome is a list of moves (0 up, 1 down, 2 left, 3 right)

from core.grid_utils import DIRECTIONS
from core.moves import step_cost


def run_genes(grid, costs, genes, start, exit_cell):
    row, col = start
    keys = frozenset()
    path = [start]
    total = 0
    bad_moves = 0
    reached = False

    for gene in genes:
        dr, dc = DIRECTIONS[gene]
        nr = row + dr
        nc = col + dc

        if nr < 0 or nr >= len(grid) or nc < 0 or nc >= len(grid[0]):
            bad_moves += 1
            continue

        cell = grid[nr][nc]
        if cell == "#" or (cell in "ABC" and cell.lower() not in keys):
            bad_moves += 1
            continue

        row = nr
        col = nc
        total += step_cost(cell, costs)
        path.append((row, col))

        if cell in "abc":
            keys = keys | frozenset([cell])

        if (row, col) == exit_cell:
            reached = True
            break

    distance = abs(row - exit_cell[0]) + abs(col - exit_cell[1])

    if reached:
        fitness = 10000 - total
    else:
        fitness = -distance * 10 - total * 0.1 - bad_moves * 0.5 + len(keys) * 15

    return fitness, path, total, reached
