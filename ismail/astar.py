# ---------- A* ----------

import heapq
import time

from core.grid_utils import find_cell, manhattan
from core.moves import get_moves
from core.results import make_result


def astar(grid, costs):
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
        f, _, state = heapq.heappop(heap)

        # old entry, skip it
        if f > cost_so_far[state] + manhattan(state, exit_cell, lowest):
            continue

        explored.append((state[0], state[1]))

        if (state[0], state[1]) == exit_cell:
            return make_result("A*", state, parent, cost_so_far, explored, start_time)

        for next_state, step in get_moves(grid, state, costs):
            new_cost = cost_so_far[state] + step
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                cost_so_far[next_state] = new_cost
                parent[next_state] = state
                count += 1
                f_new = new_cost + manhattan(next_state, exit_cell, lowest)
                heapq.heappush(heap, (f_new, count, next_state))

    return make_result("A*", None, parent, cost_so_far, explored, start_time)
