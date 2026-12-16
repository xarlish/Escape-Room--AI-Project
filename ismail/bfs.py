# ---------- BFS ----------

from collections import deque
import time

from core.grid_utils import find_cell
from core.moves import get_moves
from core.results import make_result


def bfs(grid, costs):
    start_time = time.time()
    start = find_cell(grid, "S")
    exit_cell = find_cell(grid, "E")

    start_state = (start[0], start[1], frozenset())
    queue = deque([start_state])
    parent = {start_state: None}
    cost_so_far = {start_state: 0}
    explored = []

    while queue:
        state = queue.popleft()
        explored.append((state[0], state[1]))

        if (state[0], state[1]) == exit_cell:
            return make_result("BFS", state, parent, cost_so_far, explored, start_time)

        for next_state, step in get_moves(grid, state, costs):
            if next_state not in parent:
                parent[next_state] = state
                cost_so_far[next_state] = cost_so_far[state] + step
                queue.append(next_state)

    return make_result("BFS", None, parent, cost_so_far, explored, start_time)
