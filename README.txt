Maze Escape - Starter (Python + Pygame)
======================================

Quick Start
-----------
1) Create a virtual environment (recommended)
   python -m venv .venv
   .venv\Scripts\activate   (Windows)
   source .venv/bin/activate (macOS/Linux)

2) Install dependency
   pip install pygame==2.5.2

3) Run the game
   python main.py

Controls
--------
Arrow keys or WASD to move.
R to restart, ESC to quit.
Goal: Reach the bottom-right cell.

Project Structure
-----------------
config.py   - Global constants and settings
maze.py     - Maze generation (recursive backtracking)
player.py   - Player class with wall-constrained movement
main.py     - Game loop, rendering, input, HUD

Next Steps (suggested)
----------------------
- Add difficulty options (grid size presets).
- Add traps or bonus cells (affect score/time).
- Add start/pause menu and sound effects.
- Add scoring formula: score = max(0, base - time - moves*penalty).
- Package to .exe with PyInstaller:
  pyinstaller --onefile --name MazeEscape main.py
