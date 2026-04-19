import random


def random_dna():
    """"
    Generates random DNA for one agent using bounded gene ranges.

    random.uniform(a, b) returns a random float between a and b.

    - pheromone_to_home_weight: influence of home trail reading (0.5 to 3)
    - pheromone_to_food_weight: influence of food trail reading (0.5 to 3)
    - randomness: exploration noise (0.1 to 1)
    - deposit: deposited pheromone amount (0.5 to 2)

    These genes are tuned by selection, crossover, and mutation.
    """
    return {
        # Strength of following home trail while carrying food.
        "pheromone_to_home_weight": random.uniform(0.5, 3),
        # Strength of following food trail while searching.
        "pheromone_to_food_weight": random.uniform(0.5, 3),
        # Exploration noise level.
        "randomness": random.uniform(0.1, 1),
        # Communication intensity in the environment.
        "deposit": random.uniform(0.5, 2) 
    }


def crossover(dna1, dna2):
    """
    Uniform crossover.

    Each gene has 50% chance of being inherited from either parent.
    """

    # Uniform crossover: each gene is sampled from one parent.
    return {k: random.choice([dna1[k], dna2[k]]) for k in dna1}


def mutate(dna):
    """
    Random mutation.

    Each gene has a small chance of multiplicative perturbation.
    """

    for k in dna:
        # Mutation chance per gene (20%).
        if random.random() < 0.2:
            # Multiplicative perturbation, roughly +/-30%.
            dna[k] *= random.uniform(0.7, 1.3)

    # Backward compatibility: convert old single-pheromone DNA.
    if "pheromone_weight" in dna:
        base_weight = dna.pop("pheromone_weight")
        dna["pheromone_to_home_weight"] = base_weight
        dna["pheromone_to_food_weight"] = base_weight

    # Clamp genes to valid ranges.
    dna["pheromone_to_home_weight"] = max(0.5, min(3, dna["pheromone_to_home_weight"]))
    dna["pheromone_to_food_weight"] = max(0.5, min(3, dna["pheromone_to_food_weight"]))
    dna["randomness"] = max(0.1, min(1, dna["randomness"]))
    dna["deposit"] = max(0.5, min(2, dna["deposit"]))

    return dna


def tournament_select(results, tournament_size=3):
    """
    Selects one individual using tournament selection.

    results must be a list of tuples in this format:
    [((dna_colonia_0, dna_colonia_1), score), ...]
    """
    if not results:
        raise ValueError("results cannot be empty")

    # Cap tournament size by available individuals.
    k = min(tournament_size, len(results))
    # Draw k candidates without replacement.
    candidates = random.sample(results, k)
    # Winner is candidate with the highest score.
    winner = max(candidates, key=lambda item: item[1])
    return winner[0]