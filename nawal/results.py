# ---------- BUILDING THE RESULT DICTIONARY ----------

import time


def get_path(parent, state):
    path = []
    while state is not None:
        path.append((state[0], state[1]))
        state = parent[state]
    path.reverse()
    return path


def finish_result(name, found, path, cost, explored_order, explored_count, start_time):
    time_taken = (time.time() - start_time) * 1000
    return {"algorithm": name, "found": found, "path": path, "cost": cost,
            "explored": explored_count, "explored_order": explored_order,
            "time_ms": time_taken}


def make_result(name, goal_state, parent, cost_so_far, explored, start_time):
    if goal_state is None:
        return finish_result(name, False, [], 0, explored, len(explored), start_time)
    path = get_path(parent, goal_state)
    return finish_result(name, True, path, cost_so_far[goal_state],
                         explored, len(explored), start_time)
