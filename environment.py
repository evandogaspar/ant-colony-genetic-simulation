import numpy as np
import random
from config import GRID_H, GRID_W, FOOD_COUNT, FOOD_UNITS_PER_SOURCE, EVAPORATION_RATE


class Environment:
    """
    Represents the simulation environment, including food and pheromone maps.

    Example food matrix:
    [0 0 0 5 0]
    [0 0 0 0 0]
    [3 0 0 0 0]
    [0 0 0 0 0]

    Example pheromone matrix for colony 0:
    [0.0 0.0 0.0 0.1 0.0]
    [0.0 0.0 0.0 0.0 0.0]
    [0.0 0.0 0.0 0.0 0.0]
    [0.0 0.0 0.0 0.0 0.0]

    """
    # Global simulation environment.
    # Responsible for food distribution and colony pheromone maps.
    def __init__(self):
        # Food matrix (units per cell).
        self.food = np.zeros((GRID_H, GRID_W), dtype=int)

        # Two pheromone maps per colony:
        # - to_home: return-to-home guidance trail.
        # - to_food: food-search guidance trail.
        self.pheromone = {
            0: {
                "to_home": np.zeros((GRID_H, GRID_W)),
                "to_food": np.zeros((GRID_H, GRID_W)),
            },
            1: {
                "to_home": np.zeros((GRID_H, GRID_W)),
                "to_food": np.zeros((GRID_H, GRID_W)),
            },
        }

        for _ in range(FOOD_COUNT):
            # Uniform random placement of food sources.
            x, y = random.randint(0, GRID_W - 1), random.randint(0, GRID_H - 1)

            # Add configurable units per source; source overlap is allowed.
            self.food[y][x] += FOOD_UNITS_PER_SOURCE

    def evaporate_pheromones(self):
        # Evaporation acts as environmental forgetting.
        # Without it, old trails dominate indefinitely and reduce exploration.
        for colony_id in self.pheromone:
            for trail_key in self.pheromone[colony_id]:
                self.pheromone[colony_id][trail_key] *= (1 - EVAPORATION_RATE)