# Rules and Behavior Specification

This document defines the behavioral rules used by the ant colony simulation.
Use this file as the canonical reference for system logic and tuning.

## 1. Environment Model

- The world is a toroidal 2D grid (wrap-around on both axes).
- Food is initialized in `FOOD_COUNT` random sources.
- Each source adds `FOOD_UNITS_PER_SOURCE` units to a grid cell.
- Food sources may overlap in the same cell.

Initial total food:

`FOOD_COUNT * FOOD_UNITS_PER_SOURCE`

## 2. Pheromone Model

Each colony has two pheromone maps:

- `to_home`: return guidance trail.
- `to_food`: search guidance trail.

Pheromone evaporation:

- At each simulation step, all pheromone cells are multiplied by `(1 - EVAPORATION_RATE)`.

## 3. Ant State

Each ant stores:

- Position: `(x, y)`.
- Heading angle: continuous orientation in radians.
- Carry state: `carrying` (boolean).
- Food memory:
  - `known_food` (target coordinate or `None`).
  - `known_food_ttl` (integer TTL).
- Home signal memory:
  - `home_signal_angle` (angle or `None`).
  - `home_signal_ttl` (integer TTL).
  - `home_signal_confidence` (float in `[0, 1]`).

## 4. DNA (Per Colony)

Each colony DNA uses these genes:

- `pheromone_to_home_weight`
- `pheromone_to_food_weight`
- `randomness`
- `deposit`

Backward compatibility:

- If old DNA contains only `pheromone_weight`, mutation converts it into:
  - `pheromone_to_home_weight = pheromone_weight`
  - `pheromone_to_food_weight = pheromone_weight`

## 5. Movement Rule (Per Step)

For each ant:

1. Convert current angle to a discrete move using rounded cosine/sine.
2. Apply toroidal wrap-around to get next cell.
3. Determine active trail:
   - `to_home` when carrying food.
   - `to_food` when searching.
4. Read local pheromone value from the active trail.
5. Update heading with two components:
   - Exploration noise from `randomness`.
   - Pheromone pull scaled by context-specific DNA weight.

## 6. Food Memory and Guidance

- If ant has valid `known_food` and is not carrying:
  - It receives angular bias toward remembered food.
  - `known_food_ttl` decreases each step.
- If TTL reaches zero, food memory is cleared.

When ant finds food:

- It picks one unit.
- `carrying = True`.
- Saves current cell as `known_food`.
- Resets `known_food_ttl = SIGNAL_MEMORY_STEPS`.

## 7. Home Signal Rule

Home vector update:

- While carrying, ant computes and stores the shortest toroidal angle toward home.
- Sets:
  - `home_signal_angle`
  - `home_signal_ttl = HOME_SIGNAL_MEMORY_STEPS`
  - `home_signal_confidence = 1.0`

Decay:

- Each step with active signal:
  - `home_signal_ttl -= 1`
  - `home_signal_confidence *= HOME_SIGNAL_DECAY`

Usage:

- Home signal steering is applied when:
  - ant is carrying, or
  - ant has no food memory.
- If confidence becomes too low (`< 0.05`) or TTL expires, signal is cleared.

## 8. Delivery Rule

Delivery is successful when:

- Ant is carrying, and
- Distance to home is within `HOME_DEPOSIT_RADIUS_CELLS`.

Distance uses shortest toroidal metric.

On delivery:

- `carrying = False`
- Colony score increments by `1`
- Home signal is refreshed (angle, TTL, confidence).

## 9. Pheromone Deposit Rule

Cross-deposit strategy:

- If searching (`carrying = False`): deposit on `to_home`.
- If carrying (`carrying = True`): deposit on `to_food`.

Deposit amount per step:

- `dna['deposit']`

## 10. Touch-Based Information Sharing

Ants are grouped by `(colony_id, x, y)` each step.

### 10.1 Food signal sharing

Food target is shared only when both conditions are true:

- At least one informed ant exists (`known_food` with positive TTL).
- At least one uninformed non-carrying ant exists.

Shared target:

- Uses the informed ant with highest `known_food_ttl`.

### 10.2 Home signal sharing

Home signal is shared when there is at least one informed ant with:

- `home_signal_angle` defined,
- positive TTL,
- confidence above threshold.

Receiver update:

- If receiver already has a home signal, merge via angular vector blending.
- Otherwise, copy shared angle and confidence (with small attenuation).

## 11. Evolution Rules

Population logic:

- One individual = pair of colony DNAs.
- Each individual runs a full simulation matchup.
- Fitness = sum of both colony scores.

Selection and reproduction:

- Sort by fitness descending.
- Keep best individual (elitism).
- Fill next population by tournament-selected parents + crossover + mutation.

## 12. Early Stopping and Outputs

Early stopping:

- Triggered when no relevant improvement persists for configured patience.

Saved outputs:

- `best_dna.json`
- `training_summary.json`
- Timelapse frames in `captures/` (optional)
- Checkpoint GIFs in `gifs/` (optional)
- `portfolio_simulation.gif` as latest-checkpoint copy

## 13. Known Emergent Effects

Expected at early stages:

- Local loops near home or previous food areas.
- Strong trail reinforcement around exhausted sources.
- Ant-mill-like behavior under high local pheromone coupling.

These effects usually reduce with training and parameter tuning, but may not disappear completely in fully local-rule systems.
