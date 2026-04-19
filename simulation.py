from environment import Environment
from ant import Ant
import math
from config import NUN_ANTS, GRID_H, GRID_W, SIGNAL_MEMORY_STEPS, HOME_SIGNAL_MEMORY_STEPS


class Simulation:
    def __init__(self, dna1, dna2):
        # Each matchup starts with a fresh environment for fair DNA comparison.
        self.env = Environment()

        # Colony structure: id, home, score, and DNA.
        self.colonies = [
            {"id": 0, "home": (20,20), "score": 0, "dna": dna1},
            {"id": 1, "home": (GRID_W - 20, GRID_H - 20), "score": 0, "dna": dna2}
        ]

        # Spawn all ants for each colony at the home position.
        self.ants = []
        for col in self.colonies:
            for _ in range(NUN_ANTS):
                self.ants.append(Ant(col['home'][0], col['home'][1], col))

    def step(self):
        # Update each agent.
        for ant in self.ants:
            ant.step(self.env)

        # Touch-based sharing: ants from the same colony on the same cell
        # can share recent food coordinates.
        touch_groups = {}
        for ant in self.ants:
            key = (ant.colony['id'], ant.x, ant.y)
            touch_groups.setdefault(key, []).append(ant)

        for ants_in_cell in touch_groups.values():
            if len(ants_in_cell) < 2:
                continue

            # Share only if there is at least one informed ant.
            informed_ants = [
                a for a in ants_in_cell
                if a.known_food is not None and a.known_food_ttl > 0
            ]
            if not informed_ants:
                continue

            # And at least one uninformed receiver.
            uninformed_receivers = [
                a for a in ants_in_cell
                if (not a.carrying) and (a.known_food is None or a.known_food_ttl <= 0)
            ]
            if not uninformed_receivers:
                continue

            # Use the freshest signal (highest TTL) as the shared target.
            best_signal_ant = max(informed_ants, key=lambda a: a.known_food_ttl)
            shared_target = best_signal_ant.known_food

            for ant in uninformed_receivers:
                ant.known_food = shared_target
                ant.known_food_ttl = SIGNAL_MEMORY_STEPS

            # Share home-direction signal using confidence-based fusion.
            informed_home = [
                a for a in ants_in_cell
                if a.home_signal_angle is not None and a.home_signal_ttl > 0 and a.home_signal_confidence > 0.2
            ]
            if informed_home:
                best_home_ant = max(informed_home, key=lambda a: a.home_signal_confidence)
                shared_angle = best_home_ant.home_signal_angle
                shared_conf = best_home_ant.home_signal_confidence

                for ant in ants_in_cell:
                    if ant.carrying:
                        continue

                    # If receiver already has a signal, blend angles to avoid abrupt turns.
                    if ant.home_signal_angle is not None and ant.home_signal_ttl > 0:
                        blend = 0.45
                        x = (1 - blend) * math.cos(ant.home_signal_angle) + blend * math.cos(shared_angle)
                        y = (1 - blend) * math.sin(ant.home_signal_angle) + blend * math.sin(shared_angle)
                        ant.home_signal_angle = math.atan2(y, x)
                        ant.home_signal_confidence = max(ant.home_signal_confidence, shared_conf * 0.9)
                        ant.home_signal_ttl = max(ant.home_signal_ttl, HOME_SIGNAL_MEMORY_STEPS // 2)
                    else:
                        ant.home_signal_angle = shared_angle
                        ant.home_signal_confidence = shared_conf * 0.9
                        ant.home_signal_ttl = HOME_SIGNAL_MEMORY_STEPS

        # Update global environment dynamics.
        self.env.evaporate_pheromones()