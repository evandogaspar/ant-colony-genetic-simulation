# Game window
WIDTH, HEIGHT = 1000, 600
CELL_SIZE = 4 # Size of each grid cell in pixels

# Game grid
# GRID_W = 1000 // 4 = 250
# GRID_H = 600 // 4 = 150
GRID_W = WIDTH // CELL_SIZE
GRID_H = HEIGHT // CELL_SIZE

NUN_ANTS = 50 # Number of ants per colony
FOOD_COUNT = 50 # Number of food sources
FOOD_UNITS_PER_SOURCE = 8 # Food units created per source
EVAPORATION_RATE = 0.01 # Pheromone evaporation rate
GENERATION_STEPS = 1500 # Steps per generation
TOTAL_GENERATIONS = 120 # Total generations to simulate
POPULATION_SIZE = 8 # Matchups per generation (DNA pairs tested)
MUTATION_RATE = 0.2 # Mutation rate
VISUAL_FPS = 60 # Higher FPS for faster visual training
TOURNAMENT_SIZE = 3 # Number of candidates in tournament selection
HOME_DEPOSIT_RADIUS_CELLS = 1.6 # Home radius (in cells) used to validate delivery
SIGNAL_MEMORY_STEPS = 220 # TTL for shared food-location signal
SIGNAL_FOOD_BIAS = 0.35 # Steering strength toward signaled food
HOME_SIGNAL_MEMORY_STEPS = 180 # TTL for home-location signal
HOME_SIGNAL_BIAS = 0.18 # Angular correction strength from home signal
HOME_SIGNAL_DECAY = 0.992 # Confidence decay per step for home signal

# Early stopping (stop when there is no meaningful progress)
EARLY_STOPPING_ENABLED = True
EARLY_STOPPING_PATIENCE = 30 # Generations without improvement before stopping
EARLY_STOPPING_MIN_DELTA = 0 # Minimum score gain to count as progress
TRAINING_SUMMARY_PATH = "training_summary.json"

# Timelapse snapshots
EXPORT_TIMELAPSE_FRAMES = True
TIMELAPSE_DIR = "captures"
TIMELAPSE_EVERY_N_GENERATIONS = 10 # Example: 10 -> saves generations 10, 20, 30...
TIMELAPSE_IMAGE_EXT = "png"

# GIF export for portfolio
EXPORT_GIF = True
GIF_OUTPUT_PATH = "portfolio_simulation.gif"
GIF_OUTPUT_DIR = "gifs"
GIF_SAVE_EVERY_N_GENERATIONS = 5 # Saves generation 1 and then every 5: 5, 10, 15...
GIF_CAPTURE_EVERY_N_STEPS = 2 # Captures one frame every N steps
GIF_MAX_FRAMES = 320 # Frame cap to keep GIF size reasonable
GIF_ONLY_FIRST_MATCHUP = True # In selected generations, export only the first matchup