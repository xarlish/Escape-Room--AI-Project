# ---------- POPULATION (random start, crossover and mutation) ----------

import random


def make_population(pop_size, length):
    population = []
    for i in range(pop_size):
        population.append([random.randrange(4) for j in range(length)])
    return population


def make_child(parents, length, mutation_rate):
    mom = random.choice(parents)
    dad = random.choice(parents)

    # crossover: first part from mom, rest from dad
    cut = random.randrange(length)
    child = mom[:cut] + dad[cut:]

    # mutation: change a few moves at random
    for i in range(length):
        if random.random() < mutation_rate:
            child[i] = random.randrange(4)

    return child
