import json
import importlib
import os
import pygame
from genetics import random_dna, crossover, mutate, tournament_select
from simulation import Simulation
from renderer import Renderer
from config import (
    GENERATION_STEPS,
    TOTAL_GENERATIONS,
    POPULATION_SIZE,
    VISUAL_FPS,
    TOURNAMENT_SIZE,
    EARLY_STOPPING_ENABLED,
    EARLY_STOPPING_PATIENCE,
    EARLY_STOPPING_MIN_DELTA,
    TRAINING_SUMMARY_PATH,
    EXPORT_TIMELAPSE_FRAMES,
    TIMELAPSE_DIR,
    TIMELAPSE_EVERY_N_GENERATIONS,
    TIMELAPSE_IMAGE_EXT,
    EXPORT_GIF,
    GIF_OUTPUT_PATH,
    GIF_OUTPUT_DIR,
    GIF_SAVE_EVERY_N_GENERATIONS,
    GIF_CAPTURE_EVERY_N_STEPS,
    GIF_MAX_FRAMES,
    GIF_ONLY_FIRST_MATCHUP,
    WIDTH,
    HEIGHT,
)

# Pillow is optional and only needed for GIF export.
try:
    Image = importlib.import_module("PIL.Image")
except ModuleNotFoundError:
    Image = None


def should_save_timelapse_frame(generation_index):
    # Convert 0-based index to human-readable generation number.
    generation_number = generation_index + 1
    # Save only at configured generation checkpoints.
    return generation_number % TIMELAPSE_EVERY_N_GENERATIONS == 0


def should_save_gif_for_generation(generation_index):
    # Convert 0-based index to human-readable generation number.
    generation_number = generation_index + 1
    # Save generation 1, then periodic checkpoints.
    return generation_number == 1 or generation_number % GIF_SAVE_EVERY_N_GENERATIONS == 0


def should_capture_frame(matchup_index, step, captured_count):
    # Safety cap for GIF size.
    if captured_count >= GIF_MAX_FRAMES:
        return False

    # Temporal subsampling to reduce file size.
    if step % GIF_CAPTURE_EVERY_N_STEPS != 0:
        return False

    # Capture any matchup/generation when focused mode is disabled.
    if not GIF_ONLY_FIRST_MATCHUP:
        return True

    # Focused mode: capture only first matchup in selected generations.
    return matchup_index == 1


gif_enabled = EXPORT_GIF

# If GIF export is enabled without Pillow, disable GIF export gracefully.
if gif_enabled and Image is None:
    print("Pillow nao instalado. Desativando exportacao de GIF.")
    gif_enabled = False

# Ensure timelapse directory exists.
if EXPORT_TIMELAPSE_FRAMES:
    os.makedirs(TIMELAPSE_DIR, exist_ok=True)

# Ensure checkpoint GIF output directory exists.
if gif_enabled:
    os.makedirs(GIF_OUTPUT_DIR, exist_ok=True)

# Initial population: each individual contains two DNAs (one per colony).
population = [(random_dna(), random_dna()) for _ in range(POPULATION_SIZE)]
renderer = Renderer()
clock = pygame.time.Clock()

# Track best model and stopping criterion.
best_model = None
best_score = float("-inf")
best_generation = 0
stagnant_generations = 0
stop_reason = "max_generations"
executed_generations = 0

# Outer evolution loop.
for generation in range(TOTAL_GENERATIONS):
    executed_generations = generation + 1
    # Store performance of each individual in this generation.
    results = []
    generation_number = generation + 1
    save_generation_gif = gif_enabled and should_save_gif_for_generation(generation)
    generation_gif_frames = []

    # Each population individual runs one full simulation matchup.
    for matchup_index, (dna1, dna2) in enumerate(population, start=1):
        sim = Simulation(dna1, dna2)

        # Per-step simulation loop.
        for step in range(GENERATION_STEPS):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

            # Advance agent and environment dynamics by one tick.
            sim.step()

            # Runtime metrics for HUD.
            carrying_by_colony = {
                0: sum(1 for ant in sim.ants if ant.colony['id'] == 0 and ant.carrying),
                1: sum(1 for ant in sim.ants if ant.colony['id'] == 1 and ant.carrying),
            }
            home_signal_by_colony = {
                0: sum(
                    1
                    for ant in sim.ants
                    if ant.colony['id'] == 0 and ant.home_signal_confidence >= 0.5
                ),
                1: sum(
                    1
                    for ant in sim.ants
                    if ant.colony['id'] == 1 and ant.home_signal_confidence >= 0.5
                ),
            }

            # Data displayed in HUD.
            hud_data = {
                "generation": generation + 1,
                "total_generations": TOTAL_GENERATIONS,
                "step": step + 1,
                "total_steps": GENERATION_STEPS,
                "matchup": matchup_index,
                "total_matchups": POPULATION_SIZE,
                "score_0": sim.colonies[0]['score'],
                "score_1": sim.colonies[1]['score'],
                "carrying_0": carrying_by_colony[0],
                "carrying_1": carrying_by_colony[1],
                "home_signal_0": home_signal_by_colony[0],
                "home_signal_1": home_signal_by_colony[1],
                "food_remaining": int(sim.env.food.sum()),
            }

            # Render current state.
            renderer.draw(sim, hud_data)

            # Optional frame capture for GIF generation.
            if save_generation_gif and should_capture_frame(matchup_index, step, len(generation_gif_frames)):
                frame_bytes = pygame.image.tostring(renderer.screen, "RGB")
                frame = Image.frombytes("RGB", (WIDTH, HEIGHT), frame_bytes)
                generation_gif_frames.append(frame)

            # Control visual simulation speed.
            clock.tick(VISUAL_FPS)

        # Individual fitness is sum of both colony scores.
        score = sum(c['score'] for c in sim.colonies)
        results.append(((dna1, dna2), score))

    # Sort from highest to lowest fitness.
    results.sort(key=lambda x: x[1], reverse=True)

    best = results[0][0]
    generation_best_score = results[0][1]

    # Update global best and stagnation counter.
    if generation_best_score >= best_score + EARLY_STOPPING_MIN_DELTA:
        best_score = generation_best_score
        best_model = best
        best_generation = generation + 1
        stagnant_generations = 0
    else:
        stagnant_generations += 1

    # Save current global best DNA.
    if best_model is not None:
        with open("best_dna.json","w") as f:
            json.dump(best_model, f, indent=4)

    # Elitism: keep the best individual unchanged.
    new_population = [best]

    # Reproduce until the new population is full.
    while len(new_population) < POPULATION_SIZE:
        # Select parents by tournament.
        p1 = tournament_select(results, TOURNAMENT_SIZE)
        p2 = tournament_select(results, TOURNAMENT_SIZE)

        # Generate children via crossover + mutation.
        child1 = mutate(crossover(p1[0], p2[0]))
        child2 = mutate(crossover(p1[1], p2[1]))

        new_population.append((child1, child2))

    # Replace current population with next generation.
    population = new_population

    print(f"Generation {generation + 1} best score: {generation_best_score}")

    # Save timelapse frame at configured generation intervals.
    if EXPORT_TIMELAPSE_FRAMES and should_save_timelapse_frame(generation):
        frame_name = f"gen_{generation_number:04d}.{TIMELAPSE_IMAGE_EXT}"
        frame_path = os.path.join(TIMELAPSE_DIR, frame_name)
        pygame.image.save(renderer.screen, frame_path)
        print(f"Snapshot salvo: {frame_path}")

    # Export checkpoint GIF for the current generation.
    if save_generation_gif and generation_gif_frames:
        frame_duration_ms = int((1000 / VISUAL_FPS) * GIF_CAPTURE_EVERY_N_STEPS)
        gif_name = f"gen_{generation_number:04d}.gif"
        gif_path = os.path.join(GIF_OUTPUT_DIR, gif_name)
        generation_gif_frames[0].save(
            gif_path,
            save_all=True,
            append_images=generation_gif_frames[1:],
            duration=frame_duration_ms,
            loop=0,
            optimize=True,
        )
        print(f"GIF salvo: {gif_path} ({len(generation_gif_frames)} frames)")

    # Early stop when there is no relevant gain for many generations.
    if EARLY_STOPPING_ENABLED and stagnant_generations >= EARLY_STOPPING_PATIENCE:
        stop_reason = "early_stopping"
        print(
            "Parada antecipada: sem melhora significativa por "
            f"{stagnant_generations} geracoes."
        )
        break

# Compatibility: copy latest checkpoint GIF to the legacy output path.
if gif_enabled and os.path.isdir(GIF_OUTPUT_DIR):
    checkpoint_files = sorted(
        [f for f in os.listdir(GIF_OUTPUT_DIR) if f.lower().endswith(".gif")]
    )
    if checkpoint_files:
        latest_checkpoint = os.path.join(GIF_OUTPUT_DIR, checkpoint_files[-1])
        with open(latest_checkpoint, "rb") as src, open(GIF_OUTPUT_PATH, "wb") as dst:
            dst.write(src.read())
        print(f"GIF final (ultimo checkpoint) salvo em: {GIF_OUTPUT_PATH}")

# Safety fallback if no generation updates best_model.
if best_model is None:
    best_model = population[0]
    best_score = 0
    best_generation = 1

# Save final global best model.
with open("best_dna.json", "w") as f:
    json.dump(best_model, f, indent=4)

# Training summary for audit and portfolio use.
summary = {
    "executed_generations": executed_generations,
    "max_generations": TOTAL_GENERATIONS,
    "stop_reason": stop_reason,
    "best_score": best_score,
    "best_generation": best_generation,
    "early_stopping": {
        "enabled": EARLY_STOPPING_ENABLED,
        "patience": EARLY_STOPPING_PATIENCE,
        "min_delta": EARLY_STOPPING_MIN_DELTA,
        "stagnant_generations": stagnant_generations,
    },
}

# Persist summary to JSON.
with open(TRAINING_SUMMARY_PATH, "w") as f:
    json.dump(summary, f, indent=4)

print("Melhor modelo final salvo em: best_dna.json")
print(f"Resumo de treino salvo em: {TRAINING_SUMMARY_PATH}")

pygame.quit()
