# ---------- GENETIC ALGORITHM (main loop) ----------

import time

from core.grid_utils import find_cell
from core.results import finish_result
from genetic_solver.fitness import run_genes
from genetic_solver.population import make_population, make_child


def genetic(grid, costs, pop_size=100, generations=150, mutation_rate=0.04):
    start_time = time.time()
    start = find_cell(grid, "S")
    exit_cell = find_cell(grid, "E")
    length = len(grid) * len(grid[0])

    population = make_population(pop_size, length)

    best_path = None
    best_cost = None
    no_improve = 0
    explored_order = []
    evaluated = 0

    for generation in range(generations):
        scored = []
        for genes in population:
            fitness, path, total, reached = run_genes(grid, costs, genes, start, exit_cell)
            scored.append((fitness, genes, path, total, reached))
            evaluated += 1

        scored.sort(key=lambda item: item[0], reverse=True)
        top = scored[0]
        explored_order.append(top[2][-1])

        # remember the cheapest solution found so far
        if top[4] and (best_cost is None or top[3] < best_cost):
            best_cost = top[3]
            best_path = top[2]
            no_improve = 0
        elif best_cost is not None:
            no_improve += 1

        if no_improve >= 25:
            break

        # next generation: keep the best, then crossover + mutation
        new_population = [item[1] for item in scored[:5]]
        parents = [item[1] for item in scored[:pop_size // 2]]

        while len(new_population) < pop_size:
            new_population.append(make_child(parents, length, mutation_rate))

        population = new_population

    if best_path is None:
        return finish_result("Genetic", False, [], 0, explored_order, evaluated, start_time)
    return finish_result("Genetic", True, best_path, best_cost, explored_order, evaluated, start_time)
