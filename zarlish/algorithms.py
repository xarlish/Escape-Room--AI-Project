# ---------- ALGORITHM LIST (name -> function, the GUI uses this for its menu) ----------

from search.bfs import bfs
from search.dfs import dfs
from search.ucs import ucs
from search.greedy import greedy
from search.astar import astar
from genetic_solver.genetic import genetic

algorithms = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "Greedy": greedy,
              "A*": astar, "Genetic": genetic}
