# ---------- GREEDY BEST-FIRST ----------

import heapq
import time

from core.grid_utils import find_cell, manhattan
from core.moves import get_moves
from core.results import make_result


def greedy(grid, costs):
    start_time = time.time()
    start = find_cell(grid, "S")
    exit_cell = find_cell(grid, "E")
    lowest = min(costs.values())

    start_state = (start[0], start[1], frozenset())
    count = 0
    heap = [(manhattan(start_state, exit_cell, lowest), count, start_state)]
    parent = {start_state: None}
    cost_so_far = {start_state: 0}
    explored = []

    while heap:
        h, _, state = heapq.heappop(heap)
        explored.append((state[0], state[1]))

        if (state[0], state[1]) == exit_cell:
            return make_result("Greedy", state, parent, cost_so_far, explored, start_time)

        for next_state, step in get_moves(grid, state, costs):
            if next_state not in parent:
                parent[next_state] = state
                cost_so_far[next_state] = cost_so_far[state] + step
                count += 1
                heapq.heappush(heap, (manhattan(next_state, exit_cell, lowest), count, next_state))

    return make_result("Greedy", None, parent, cost_so_far, explored, start_time)
