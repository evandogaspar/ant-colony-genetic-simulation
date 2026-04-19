# Ant Colony Simulation with Genetic Evolution

This project is an agent-based simulation where two ant colonies compete for resources on a 2D grid.
Behavior is optimized over generations using a genetic algorithm.

## Evolution GIF Gallery

| Gen 1 | Gen 5 |
|---|---|
| ![Generation 1](gifs/gen_0001.gif) | ![Generation 5](gifs/gen_0005.gif) |

| Gen 10 | Gen 15 |
|---|---|
| ![Generation 10](gifs/gen_0010.gif) | ![Generation 15](gifs/gen_0015.gif) |

| Gen 20 | Gen 25 |
|---|---|
| ![Generation 20](gifs/gen_0020.gif) | ![Generation 25](gifs/gen_0025.gif) |

| Gen 30 | Gen 35 |
|---|---|
| ![Generation 30](gifs/gen_0030.gif) | ![Generation 35](gifs/gen_0035.gif) |

| Gen 40 | Gen 45 |
|---|---|
| ![Generation 40](gifs/gen_0040.gif) | ![Generation 45](gifs/gen_0045.gif) |

## Overview

- 2D grid environment with food and pheromones.
- Two pheromone trails per colony: `to_home` and `to_food`.
- Local food memory in ants, with touch-based signal sharing.
- Evolutionary colony DNA controlling exploration, trail following, and pheromone deposit.
- Evolution pipeline with elitism, tournament selection, crossover, and mutation.
- Early stopping when learning stagnates.

## Current Features

- Real-time Pygame rendering with a HUD and score tracking.
- Distinct colors for home and food trails.
- Scoring based on delivery at home (with configurable deposit radius).
- Food-location and home-signal sharing when ants from the same colony touch.
- Snapshot export and checkpoint GIF export.
- Best DNA and training summary saved automatically.

## Documentation

- Detailed rules and behavior specification: `docs/rules-and-behavior.md`

## Project Structure

```text
formigas/
|- ant.py
|- config.py
|- docs/
|  `- rules-and-behavior.md
|- environment.py
|- genetics.py
|- main.py
|- renderer.py
|- simulation.py
|- requirements.txt
`- README.md
```

## Requirements

- Python 3.11+
- pip

## Installation

```powershell
py -3.11 -m venv venv
.\venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

```powershell
python .\main.py
```

## Colony DNA

Each colony uses a DNA with these genes:

- `pheromone_to_home_weight`: weight for following the return-home trail.
- `pheromone_to_food_weight`: weight for following the food-search trail.
- `randomness`: exploration noise level.
- `deposit`: pheromone deposit intensity.

Note: the code supports backward compatibility with older DNAs that only have `pheromone_weight`.

## Evolution Cycle

1. Each population individual is a pair of DNAs (red colony and blue colony).
2. Each individual runs a full simulation matchup.
3. Fitness is the total delivered score from both colonies.
4. Parents are selected with tournament selection.
5. New individuals are generated with crossover and mutation.
6. The new population replaces the previous generation.

## Touch-Based Signal Sharing

- Ants can keep a temporary memory of a known food location.
- When ants from the same colony touch (same cell), an informed ant can share that signal with an uninformed ant.
- The shared signal expires after a configurable TTL.

Controls in `config.py`:

- `SIGNAL_MEMORY_STEPS`
- `SIGNAL_FOOD_BIAS`

## Food in the Environment

Total initial food is:

`FOOD_COUNT * FOOD_UNITS_PER_SOURCE`

Controls in `config.py`:

- `FOOD_COUNT`
- `FOOD_UNITS_PER_SOURCE`

## Key Configuration Parameters

- Simulation: `NUN_ANTS`, `GENERATION_STEPS`, `TOTAL_GENERATIONS`, `POPULATION_SIZE`, `VISUAL_FPS`
- Evolution: `TOURNAMENT_SIZE`, `MUTATION_RATE`
- Pheromone: `EVAPORATION_RATE`
- Home deposit radius: `HOME_DEPOSIT_RADIUS_CELLS`
- Touch signal: `SIGNAL_MEMORY_STEPS`, `SIGNAL_FOOD_BIAS`
- Early stopping: `EARLY_STOPPING_ENABLED`, `EARLY_STOPPING_PATIENCE`, `EARLY_STOPPING_MIN_DELTA`

## Generated Outputs

- `best_dna.json`: best model found.
- `training_summary.json`: execution/training summary.
- `captures/gen_XXXX.png`: timelapse snapshots (optional).
- `gifs/gen_XXXX.gif`: generation checkpoint GIFs (optional).
- `portfolio_simulation.gif`: copy of the latest checkpoint GIF.

## Export Timelapse Video

```powershell
ffmpeg -framerate 6 -i captures/gen_%04d.png -c:v libx264 -pix_fmt yuv420p evolution.mp4
```

## Notes

- This project focuses on evolutionary AI and emergent behavior.
- Intended for educational and experimental use.
- For full operational logic and rule details, see `docs/rules-and-behavior.md`.