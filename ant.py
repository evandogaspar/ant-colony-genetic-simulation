import math
import random
from config import (
    GRID_W,
    GRID_H,
    HOME_DEPOSIT_RADIUS_CELLS,
    SIGNAL_MEMORY_STEPS,
    SIGNAL_FOOD_BIAS,
    HOME_SIGNAL_MEMORY_STEPS,
    HOME_SIGNAL_BIAS,
    HOME_SIGNAL_DECAY,
)


class Ant:
    # Each Ant instance represents one individual agent in the simulation.
    # It moves, interacts with food, and lays pheromone trails.
    def __init__(self, x, y, colony):
        # Current position on the grid.
        self.x, self.y = x, y
        # Reference to colony data (id, home, score, dna).
        self.colony = colony

        # Internal heading state in continuous angle space.
        self.angle = random.uniform(0, 2 * math.pi)
        # Task state: False = searching food, True = returning home.
        self.carrying = False
        # Memory of a shared/observed food coordinate.
        self.known_food = None
        self.known_food_ttl = 0
        # Angular memory of home direction with temporal confidence.
        self.home_signal_angle = None
        self.home_signal_ttl = 0
        self.home_signal_confidence = 0.0

    def _torus_delta_to(self, target_x, target_y):
        delta_x = target_x - self.x
        delta_y = target_y - self.y
        if abs(delta_x) > GRID_W / 2:
            delta_x -= math.copysign(GRID_W, delta_x)
        if abs(delta_y) > GRID_H / 2:
            delta_y -= math.copysign(GRID_H, delta_y)
        return delta_x, delta_y

    def _angle_diff(self, target_angle, current_angle):
        return (target_angle - current_angle + math.pi) % (2 * math.pi) - math.pi

    def step(self, env):
        # DNA controls exploration, trail following, and pheromone deposition.
        dna = self.colony['dna']

        # Convert continuous heading into a discrete grid move.
        dx, dy = round(math.cos(self.angle)), round(math.sin(self.angle))
        # Toroidal world: crossing one edge wraps around to the opposite side.
        nx, ny = (self.x + dx) % GRID_W, (self.y + dy) % GRID_H

        # Choose the trail type based on current task state.
        follow_trail = "to_home" if self.carrying else "to_food"

        # Context-specific pheromone reading weight.
        if self.carrying:
            pheromone_weight = dna.get("pheromone_to_home_weight", dna.get("pheromone_weight", 1.0))
        else:
            pheromone_weight = dna.get("pheromone_to_food_weight", dna.get("pheromone_weight", 1.0))

        # NumPy indexing is [y][x].
        pher = env.pheromone[self.colony['id']][follow_trail][ny][nx]

        # Exploration noise.
        self.angle += random.uniform(-dna['randomness'], dna['randomness'])

        # If food memory exists and the ant is searching, bias heading toward target.
        if not self.carrying and self.known_food is not None and self.known_food_ttl > 0:
            target_x, target_y = self.known_food
            delta_x, delta_y = self._torus_delta_to(target_x, target_y)

            angle_to_food = math.atan2(delta_y, delta_x)
            self.angle += SIGNAL_FOOD_BIAS * self._angle_diff(angle_to_food, self.angle)
            self.known_food_ttl -= 1
        elif self.known_food_ttl > 0:
            self.known_food_ttl -= 1

        if self.known_food_ttl <= 0:
            self.known_food = None
            self.known_food_ttl = 0

        # Update and apply home signal (vector + confidence).
        home_x, home_y = self.colony['home']
        home_dx, home_dy = self._torus_delta_to(home_x, home_y)
        angle_to_home = math.atan2(home_dy, home_dx)

        # Carrying food reinforces home-vector confidence.
        if self.carrying:
            self.home_signal_angle = angle_to_home
            self.home_signal_ttl = HOME_SIGNAL_MEMORY_STEPS
            self.home_signal_confidence = 1.0

        if self.home_signal_ttl > 0 and self.home_signal_angle is not None:
            self.home_signal_ttl -= 1
            self.home_signal_confidence *= HOME_SIGNAL_DECAY

            # Apply home-direction compass while carrying or without food signal.
            if self.carrying or self.known_food is None:
                home_turn = self._angle_diff(self.home_signal_angle, self.angle)
                self.angle += HOME_SIGNAL_BIAS * self.home_signal_confidence * home_turn

        if self.home_signal_ttl <= 0 or self.home_signal_confidence < 0.05:
            self.home_signal_angle = None
            self.home_signal_ttl = 0
            self.home_signal_confidence = 0.0

        # Pheromone-guided steering.
        self.angle += pher * 0.05 * pheromone_weight

        # Apply movement.
        self.x, self.y = nx, ny

        # Pick up food from current cell if available.
        if not self.carrying and env.food[ny][nx] > 0:
            self.carrying = True
            # Consume one food unit.
            env.food[ny][nx] -= 1
            # Save discovered location for local sharing.
            self.known_food = (nx, ny)
            self.known_food_ttl = SIGNAL_MEMORY_STEPS

        # Delivery: score when entering home radius (not just center pixel).
        delta_x = abs(nx - home_x)
        delta_y = abs(ny - home_y)
        # Shortest toroidal distance to home.
        delta_x = min(delta_x, GRID_W - delta_x)
        delta_y = min(delta_y, GRID_H - delta_y)
        dist_to_home = math.hypot(delta_x, delta_y)

        if self.carrying and dist_to_home <= HOME_DEPOSIT_RADIUS_CELLS:
            self.carrying = False
            self.colony['score'] += 1
            # Reinforce home signal when reaching nest.
            self.home_signal_angle = angle_to_home
            self.home_signal_ttl = HOME_SIGNAL_MEMORY_STEPS
            self.home_signal_confidence = 1.0

        # Cross-deposit rule:
        # - Searching deposits home trail (to_home).
        # - Carrying deposits food trail (to_food).
        deposit_trail = "to_food" if self.carrying else "to_home"
        env.pheromone[self.colony['id']][deposit_trail][ny][nx] += dna['deposit']

