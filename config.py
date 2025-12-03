# config.py

WINDOW_TITLE = "Maze Escape"
WIDTH, HEIGHT = 800, 800
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WALL = (35, 35, 35)
PATH = (220, 220, 220)
PLAYER_COLOR = (30, 144, 255)
EXIT_COLOR = (46, 204, 113)
TEXT = (20, 20, 20)
HUD_BG = (245, 245, 245)
MENU_BG = (40, 40, 40)
BTN_COLOR = (70, 130, 180)
BTN_HOVER = (100, 149, 237)
TRAP_COLOR = (200, 60, 60)
BONUS_COLOR = (218, 165, 32)

SOUND_ENABLED = True

DIFFICULTY = "Medium"
DIFFICULTY_SETTINGS = {
    "Easy":   {"GRID_COLS": 15, "GRID_ROWS": 15, "CELL_SIZE": 40},
    "Medium": {"GRID_COLS": 20, "GRID_ROWS": 20, "CELL_SIZE": 36},
    "Hard":   {"GRID_COLS": 25, "GRID_ROWS": 25, "CELL_SIZE": 32},
}

BASE_SCORE = 1000
TIME_PENALTY_PER_SEC = 5
MOVE_PENALTY = 0

BONUS_POINTS = 100
TRAP_POINTS = -50
PELLET_POINTS = 10
POWER_POINTS = 50

TRAP_DENSITY = 1 / 45
BONUS_DENSITY = 1 / 45

AI_UPDATE_INTERVAL = 10.0
AI_FLASH_DURATION = 2.0
AI_HIGHLIGHT_COLOR = (255, 80, 80)
AI_LOG_DURATION = 3.0

# Ghost / boss-level settings
GHOST_PENALTY = -150          # score change per ghost hit
GHOST_MOVE_DELAY = 0.35       # seconds between ghost moves (bigger = slower)
GHOST_AGGRO_RADIUS = 6        # tiles; within this distance they use smart chase
