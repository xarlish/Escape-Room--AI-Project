# ---------- SOLVE FUNCTION (the GUI will call this) ----------

from core.costs import default_costs
from genetic_solver.algorithms import algorithms


def solve(grid, algo_name, costs=None):
    if costs is None:
        costs = default_costs
    return algorithms[algo_name](grid, costs)
