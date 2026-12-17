# ---------- UCS ----------

import heapq
import time

from core.grid_utils import find_cell
from core.moves import get_moves
from core.results import make_result


def ucs(grid, costs):
    start_time = time.time()
    start = find_cell(grid, "S")
    exit_cell = find_cell(grid, "E")

    start_state = (start[0], start[1], frozenset())
    count = 0  # tie breaker so the heap never compares states
    heap = [(0, count, start_state)]
    parent = {start_state: None}
    cost_so_far = {start_state: 0}
    explored = []

    while heap:
        g, _, state = heapq.heappop(heap)

        # old entry, we already found a cheaper way here
        if g > cost_so_far[state]:
            continue

        explored.append((state[0], state[1]))

        if (state[0], state[1]) == exit_cell:
            return make_result("UCS", state, parent, cost_so_far, explored, start_time)

        for next_state, step in get_moves(grid, state, costs):
            new_cost = g + step
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                cost_so_far[next_state] = new_cost
                parent[next_state] = state
                count += 1
                heapq.heappush(heap, (new_cost, count, next_state))

    return make_result("UCS", None, parent, cost_so_far, explored, start_time)
