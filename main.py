# main.py
# Maze Escape – Level 1 (simple) + Level 2 Boss (ghosts, no traps)

import pygame
import time
import math
import array
import random
from typing import Optional, TypedDict, Tuple, List, Set

from config import *
from maze import Maze, toggle_random_wall, open_random_wall, place_special_cells
from player import Player
from theme import ThemeManager

Coord = Tuple[int, int]


class SoundPack(TypedDict):
    trap: Optional[pygame.mixer.Sound]
    bonus: Optional[pygame.mixer.Sound]
    win: Optional[pygame.mixer.Sound]
    ai: Optional[pygame.mixer.Sound]
    ambient: Optional[pygame.mixer.Sound]
    ambient_ch: Optional[pygame.mixer.Channel]


class Ghost:
    def __init__(self, x: int, y: int, color, move_delay: float = 0.35) -> None:
        self.x = x
        self.y = y
        self.color = color
        self.move_delay = move_delay
        self.last_move = 0.0
        self.last_dir = "N"

    def possible_dirs(self, maze: Maze) -> List[str]:
        dirs = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
        options: List[str] = []
        for d, (dx, dy) in dirs.items():
            nx, ny = self.x + dx, self.y + dy
            if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                if not maze.grid[self.x][self.y].walls[d]:
                    options.append(d)
        return options

    def random_dir(self, maze: Maze) -> Optional[str]:
        options = self.possible_dirs(maze)
        if not options:
            return None
        rev = {"N": "S", "S": "N", "E": "W", "W": "E"}
        non_rev = [d for d in options if d != rev.get(self.last_dir)]
        if non_rev:
            return random.choice(non_rev)
        return random.choice(options)

    def move(self, direction: str, maze: Maze) -> None:
        dirs = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
        if direction not in dirs:
            return
        dx, dy = dirs[direction]
        nx, ny = self.x + dx, self.y + dy
        if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
            if not maze.grid[self.x][self.y].walls[direction]:
                self.x, self.y = nx, ny
                self.last_dir = direction


def make_tone(freq: int = 440, ms: int = 120, vol: float = 0.5, rate: int = 44100) -> pygame.mixer.Sound:
    n = int(rate * (ms / 1000))
    amp = int(32767 * vol)
    buf = array.array("h", [int(amp * math.sin(2 * math.pi * freq * i / rate)) for i in range(n)])
    return pygame.mixer.Sound(buffer=buf)


def init_sounds(theme_freq: int) -> SoundPack:
    s: SoundPack = {
        "trap": None,
        "bonus": None,
        "win": None,
        "ai": None,
        "ambient": None,
        "ambient_ch": None,
    }
    if not SOUND_ENABLED:
        return s
    try:
        pygame.mixer.pre_init(44100, -16, 1, 256)
        pygame.mixer.init()
        s["trap"] = make_tone(200)
        s["bonus"] = make_tone(880)
        s["win"] = make_tone(660, 220)
        s["ai"] = make_tone(400, 200)
    except Exception:
        pass
    return s


def draw_text_center(surface: pygame.Surface, text: str, y: int, font: pygame.font.Font, color) -> None:
    label = font.render(text, True, color)
    rect = label.get_rect(center=(surface.get_width() // 2, y))
    surface.blit(label, rect)


def draw_button(surface: pygame.Surface, text: str, y: int, font: pygame.font.Font, color_text, color_bg) -> pygame.Rect:
    rect = pygame.Rect(surface.get_width() // 2 - 120, y - 25, 240, 50)
    pygame.draw.rect(surface, color_bg, rect, border_radius=10)
    label = font.render(text, True, color_text)
    surface.blit(label, label.get_rect(center=rect.center))
    return rect


def draw_help(screen: pygame.Surface, font: pygame.font.Font, big: pygame.font.Font, text_color, hud_bg, level: int) -> None:
    overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
    overlay.fill((*hud_bg, 200))
    screen.blit(overlay, (0, 0))
    if level == 1:
        lines = [
            "LEVEL 1",
            "Move: Arrow Keys / WASD",
            "Reach the green exit square",
            "Gold bonus +100, Red trap -50",
            "Score starts at 1000 and drops over time",
            "P Pause  R Restart  H Help  T Theme  ESC Menu",
        ]
    else:
        lines = [
            "LEVEL 2 - BOSS",
            "Move: Arrow Keys / WASD",
            "Ghosts chase you – avoid them",
            "Gold bonus +100, Ghost hit -150",
            "No red traps in this level",
            "P Pause  R Restart  H Help  T Theme  ESC Menu",
        ]
    y = 140
    for i, line in enumerate(lines):
        f = big if i == 0 else font
        draw_text_center(screen, line, y, f, text_color)
        y += 45


def find_path(maze: Maze, start: Coord, end: Coord) -> List[str]:
    from collections import deque

    q = deque([start])
    came: dict[Coord, Optional[Tuple[int, int, str]]] = {start: None}
    while q:
        cx, cy = q.popleft()
        if (cx, cy) == end:
            break
        for d, (dx, dy) in {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}.items():
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                if not maze.grid[cx][cy].walls[d] and (nx, ny) not in came:
                    came[(nx, ny)] = (cx, cy, d)
                    q.append((nx, ny))
    if end not in came:
        return []
    path: List[str] = []
    cur = end
    while cur != start:
        prev = came[cur]
        if prev is None:
            break
        px, py, d = prev
        path.append(d)
        cur = (px, py)
    return list(reversed(path))


def main() -> None:
    pygame.init()
    pygame.display.set_caption(WINDOW_TITLE)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 24)
    big = pygame.font.SysFont("arial", 48, bold=True)

    tm = ThemeManager()
    pal = tm.palette
    snd = init_sounds(pal["ambient_freq"])

    game_state = "MENU"
    difficulty = DIFFICULTY
    paused = False
    show_help = False
    HUD_HEIGHT = 80

    current_level = 1
    max_level = 2

    start_time = 0.0
    moves = 0
    score = 0
    traps_hit = 0
    bonuses_collected = 0
    ghost_hits = 0
    last_ghost_hit = -999.0

    maze: Maze
    player: Player
    traps: Set[Coord]
    bonuses: Set[Coord]
    ghosts: List[Ghost] = []

    last_ai_update = time.time()
    flash_walls: List[Tuple[int, int, str, float]] = []
    cell_size = 32

    def compute_score(elapsed: float) -> int:
        s_val = BASE_SCORE
        s_val -= int(elapsed) * TIME_PENALTY_PER_SEC
        s_val += bonuses_collected * BONUS_POINTS
        s_val += traps_hit * TRAP_POINTS
        s_val += ghost_hits * GHOST_PENALTY
        return max(0, s_val)

    def apply_dynamic_scaling() -> None:
        nonlocal screen, cell_size
        cfg = DIFFICULTY_SETTINGS[difficulty]
        base_cell = cfg["CELL_SIZE"]
        cols, rows = cfg["GRID_COLS"], cfg["GRID_ROWS"]
        info = pygame.display.Info()
        max_w = info.current_w - 100
        max_h = info.current_h - 150
        maze_w = cols * base_cell
        maze_h = rows * base_cell + HUD_HEIGHT
        scale = min(max_w / maze_w, max_h / maze_h, 1.0)
        cell_size = max(16, int(base_cell * scale))
        new_w = cols * cell_size
        new_h = rows * cell_size + HUD_HEIGHT
        screen = pygame.display.set_mode((new_w, new_h))

    def reset_menu_screen() -> None:
        nonlocal screen
        screen = pygame.display.set_mode((WIDTH, HEIGHT))

    def spawn_ghosts(ma: Maze) -> List[Ghost]:
        cols, rows = ma.cols, ma.rows
        positions: List[Coord] = [
            (cols - 1, 0),
            (0, rows - 1),
            (cols // 2, rows // 2),
        ]
        positions = [p for p in positions if 0 <= p[0] < cols and 0 <= p[1] < rows]
        color = tm.palette.get("TRAP_COLOR", (255, 80, 80))
        gs: List[Ghost] = []
        for x, y in positions[:2]:
            g = Ghost(x, y, color, move_delay=GHOST_MOVE_DELAY)
            g.last_move = time.time()
            gs.append(g)
        return gs

    def start_new_game() -> None:
        nonlocal start_time, moves, maze, player, score, traps, bonuses
        nonlocal traps_hit, bonuses_collected, last_ai_update, flash_walls
        nonlocal ghosts, ghost_hits, last_ghost_hit
        apply_dynamic_scaling()
        cfg = DIFFICULTY_SETTINGS[difficulty]
        ma = Maze(cfg["GRID_COLS"], cfg["GRID_ROWS"])
        ma.generate(start=(0, 0))
        ex_pos = (ma.cols - 1, ma.rows - 1)
        tr, bo = place_special_cells(ma.cols, ma.rows, (0, 0), ex_pos)

        if current_level == 2:
            tr = set(tr)
            tr.clear()

        start_time = time.time()
        moves = 0
        traps_hit = 0
        bonuses_collected = 0
        ghost_hits = 0
        score = 0
        last_ai_update = time.time()
        flash_walls.clear()
        last_ghost_hit = -999.0

        maze = ma
        player = Player(0, 0)
        traps = set(tr)
        bonuses = set(bo)
        ghosts = spawn_ghosts(ma) if current_level == 2 else []

    start_new_game()
    reset_menu_screen()
    game_state = "MENU"

    running = True
    while running:
        pal = tm.palette

        if game_state == "MENU":
            tm.draw_background(screen, time.time())
            draw_text_center(screen, "Maze Escape", 140, big, pal["TEXT"])
            draw_text_center(screen, f"Level: {current_level}/{max_level}", 200, font, pal["TEXT"])
            draw_text_center(screen, f"Difficulty: {difficulty}", 240, font, pal["TEXT"])
            play_btn = draw_button(screen, "PLAY", 320, font, pal["TEXT"], pal["WALL"])
            diff_btn = draw_button(screen, "DIFFICULTY", 390, font, pal["TEXT"], pal["WALL"])
            theme_btn = draw_button(screen, f"THEME: {tm.name}", 460, font, pal["TEXT"], pal["WALL"])
            exit_btn = draw_button(screen, "EXIT", 530, font, pal["TEXT"], pal["WALL"])
            if show_help:
                draw_help(screen, font, big, pal["TEXT"], pal["HUD_BG"], current_level)
            pygame.display.flip()

        elif game_state == "PLAY":
            tm.draw_background(screen, time.time())
            pygame.draw.rect(screen, pal["HUD_BG"], (0, 0, screen.get_width(), HUD_HEIGHT))
            elapsed = max(0.0, time.time() - start_time)
            live_score = compute_score(elapsed)
            hud = (
                f"Lvl:{current_level}  "
                f"Time:{elapsed:0.1f}s  "
                f"Moves:{moves}  "
                f"Bonus:{bonuses_collected}  "
                f"Traps:{traps_hit}  "
                f"GhostHits:{ghost_hits}  "
                f"Score:{live_score}  (H=Help)"
            )
            screen.blit(font.render(hud, True, pal["TEXT"]), (10, 10))

            offy = HUD_HEIGHT

            for x in range(maze.cols):
                for y in range(maze.rows):
                    cell = maze.grid[x][y]
                    px = x * cell_size
                    py = y * cell_size + offy
                    for d in ("N", "S", "W", "E"):
                        if cell.walls[d]:
                            col = pal["WALL"]
                            for (fx, fy, fd, ts) in flash_walls:
                                if (fx, fy, fd) == (x, y, d) and time.time() - ts < AI_FLASH_DURATION:
                                    col = pal["AI_HIGHLIGHT_COLOR"]
                            if d == "N":
                                pygame.draw.line(screen, col, (px, py), (px + cell_size, py), 2)
                            if d == "S":
                                pygame.draw.line(screen, col, (px, py + cell_size), (px + cell_size, py + cell_size), 2)
                            if d == "W":
                                pygame.draw.line(screen, col, (px, py), (px, py + cell_size), 2)
                            if d == "E":
                                pygame.draw.line(screen, col, (px + cell_size, py), (px + cell_size, py + cell_size), 2)

            ex, ey = maze.cols - 1, maze.rows - 1
            pygame.draw.rect(
                screen,
                pal["EXIT_COLOR"],
                (ex * cell_size + 3, ey * cell_size + offy + 3, cell_size - 6, cell_size - 6),
                2,
            )

            if current_level == 1:
                for (tx, ty) in traps:
                    pygame.draw.rect(
                        screen,
                        pal["TRAP_COLOR"],
                        (tx * cell_size + 5, ty * cell_size + offy + 5, cell_size - 10, cell_size - 10),
                        border_radius=4,
                    )
            for (bx, by) in bonuses:
                pygame.draw.rect(
                    screen,
                    pal["BONUS_COLOR"],
                    (bx * cell_size + 6, by * cell_size + offy + 6, cell_size - 12, cell_size - 12),
                    0,
                    border_radius=6,
                )

            if current_level == 2:
                ghost_radius = max(6, cell_size // 3)
                for g in ghosts:
                    gx = g.x * cell_size + cell_size // 2
                    gy = g.y * cell_size + offy + cell_size // 2
                    pygame.draw.circle(screen, g.color, (gx, gy), ghost_radius)

            px_draw = player.x * cell_size + cell_size // 4
            py_draw = player.y * cell_size + offy + cell_size // 4
            pygame.draw.rect(
                screen,
                pal["PLAYER_COLOR"],
                (px_draw, py_draw, cell_size // 2, cell_size // 2),
                border_radius=4,
            )

            if paused:
                draw_text_center(screen, "PAUSED", screen.get_height() // 2, big, pal["WALL"])
            if show_help:
                draw_help(screen, font, big, pal["TEXT"], pal["HUD_BG"], current_level)
            pygame.display.flip()

        elif game_state == "WIN":
            tm.draw_background(screen, time.time())
            draw_text_center(screen, "All Levels Complete!", 230, big, pal["TEXT"])
            draw_text_center(screen, f"Final Score: {score}", 300, font, pal["TEXT"])
            draw_text_center(
                screen,
                "Bonus +100, Trap -50, Ghost -150, -5 per second",
                340,
                font,
                pal["TEXT"],
            )
            draw_text_center(screen, "[R] Replay from Level 1  |  [ENTER] Menu", 390, font, pal["TEXT"])
            if show_help:
                draw_help(screen, font, big, pal["TEXT"], pal["HUD_BG"], current_level)
            pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_h:
                show_help = not show_help

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_t:
                tm.next_theme()
                pal = tm.palette

            if show_help:
                continue

            if game_state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    play_btn = pygame.Rect(screen.get_width() // 2 - 120, 320 - 25, 240, 50)
                    diff_btn = pygame.Rect(screen.get_width() // 2 - 120, 390 - 25, 240, 50)
                    theme_btn = pygame.Rect(screen.get_width() // 2 - 120, 460 - 25, 240, 50)
                    exit_btn = pygame.Rect(screen.get_width() // 2 - 120, 530 - 25, 240, 50)
                    if play_btn.collidepoint(mx, my):
                        current_level = 1
                        start_new_game()
                        game_state = "PLAY"
                    elif diff_btn.collidepoint(mx, my):
                        difficulty = (
                            "Medium"
                            if difficulty == "Easy"
                            else ("Hard" if difficulty == "Medium" else "Easy")
                        )
                    elif theme_btn.collidepoint(mx, my):
                        tm.next_theme()
                        pal = tm.palette
                    elif exit_btn.collidepoint(mx, my):
                        running = False

            elif game_state == "PLAY" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    reset_menu_screen()
                    game_state = "MENU"
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    start_new_game()
                elif (
                    not paused
                    and event.key
                    in (
                        pygame.K_UP,
                        pygame.K_DOWN,
                        pygame.K_LEFT,
                        pygame.K_RIGHT,
                        pygame.K_w,
                        pygame.K_s,
                        pygame.K_a,
                        pygame.K_d,
                    )
                ):
                    key_to_dir = {
                        pygame.K_UP: "N",
                        pygame.K_DOWN: "S",
                        pygame.K_LEFT: "W",
                        pygame.K_RIGHT: "E",
                        pygame.K_w: "N",
                        pygame.K_s: "S",
                        pygame.K_a: "W",
                        pygame.K_d: "E",
                    }
                    old = (player.x, player.y)
                    player.move(maze, key_to_dir[event.key])
                    if (player.x, player.y) != old:
                        moves += 1
                        pos = (player.x, player.y)

                        if current_level == 1 and pos in traps:
                            traps.remove(pos)
                            traps_hit += 1
                            try:
                                snd["trap"] and snd["trap"].play()
                            except Exception:
                                pass
                        if pos in bonuses:
                            bonuses.remove(pos)
                            bonuses_collected += 1
                            try:
                                snd["bonus"] and snd["bonus"].play()
                            except Exception:
                                pass

            elif game_state == "WIN" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    reset_menu_screen()
                    game_state = "MENU"
                elif event.key == pygame.K_r:
                    current_level = 1
                    start_new_game()
                    game_state = "PLAY"

        if game_state == "PLAY" and not paused and not show_help:
            now = time.time()
            flash_walls[:] = [(fx, fy, fd, ts) for (fx, fy, fd, ts) in flash_walls if now - ts < AI_FLASH_DURATION]
            if now - last_ai_update > AI_UPDATE_INTERVAL:
                elapsed = now - start_time
                score_cur = compute_score(elapsed)
                if score_cur > 3000:
                    changed = toggle_random_wall(maze)
                else:
                    changed = open_random_wall(maze)
                if changed:
                    fx, fy, fd = changed
                    flash_walls.append((fx, fy, fd, now))
                last_ai_update = now

            if current_level == 2:
                for g in ghosts:
                    if now - g.last_move >= g.move_delay:
                        dist = abs(g.x - player.x) + abs(g.y - player.y)
                        if dist <= GHOST_AGGRO_RADIUS:
                            target = (player.x, player.y)
                            path = find_path(maze, (g.x, g.y), target)
                            if path:
                                g.move(path[0], maze)
                            else:
                                rnd = g.random_dir(maze)
                                if rnd:
                                    g.move(rnd, maze)
                        else:
                            rnd = g.random_dir(maze)
                            if rnd:
                                g.move(rnd, maze)
                        g.last_move = now

                if now - last_ghost_hit >= 1.0:
                    for g in ghosts:
                        if g.x == player.x and g.y == player.y:
                            ghost_hits += 1
                            player.x, player.y = 0, 0
                            last_ghost_hit = now
                            try:
                                snd["trap"] and snd["trap"].play()
                            except Exception:
                                pass
                            break

            reached_exit = (player.x, player.y) == (maze.cols - 1, maze.rows - 1)
            if reached_exit:
                elapsed = time.time() - start_time
                score = compute_score(elapsed)
                if current_level < max_level:
                    current_level += 1
                    start_new_game()
                else:
                    try:
                        snd["win"] and snd["win"].play()
                    except Exception:
                        pass
                    game_state = "WIN"

        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
