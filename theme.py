# theme.py
# v7 – Cyber-style multi-theme system: all neon grid variants

import math, random, pygame

# ---------- Theme Palettes ----------
THEMES = [
    {
        "name": "Cyber Grid",
        "WALL": (20, 220, 255),
        "PATH": (10, 12, 18),
        "HUD_BG": (18, 24, 36),
        "MENU_BG": (8, 10, 16),
        "PLAYER_COLOR": (0, 200, 255),
        "EXIT_COLOR": (60, 230, 140),
        "TEXT": (230, 240, 255),
        "TRAP_COLOR": (255, 70, 90),
        "BONUS_COLOR": (80, 240, 140),
        "AI_HIGHLIGHT_COLOR": (0, 255, 255),
        "ambient_freq": 220,
        "bg": {"type": "stars", "count": 140, "speed": 14.0},
    },
    {
        "name": "Magenta Matrix",
        "WALL": (255, 60, 200),
        "PATH": (8, 6, 18),
        "HUD_BG": (24, 12, 32),
        "MENU_BG": (12, 6, 20),
        "PLAYER_COLOR": (255, 120, 230),
        "EXIT_COLOR": (80, 255, 190),
        "TEXT": (245, 230, 255),
        "TRAP_COLOR": (255, 90, 120),
        "BONUS_COLOR": (200, 255, 120),
        "AI_HIGHLIGHT_COLOR": (255, 160, 230),
        "ambient_freq": 200,
        "bg": {"type": "grid", "speed": 0.35, "glow": 0.35},
    },
    {
        "name": "Synthwave Night",
        "WALL": (255, 140, 60),
        "PATH": (6, 4, 16),
        "HUD_BG": (24, 10, 40),
        "MENU_BG": (12, 6, 28),
        "PLAYER_COLOR": (120, 220, 255),
        "EXIT_COLOR": (255, 220, 120),
        "TEXT": (250, 235, 255),
        "TRAP_COLOR": (255, 80, 120),
        "BONUS_COLOR": (255, 190, 80),
        "AI_HIGHLIGHT_COLOR": (255, 200, 120),
        "ambient_freq": 180,
        "bg": {"type": "grid", "speed": 0.2, "glow": 0.4},
    },
    {
        "name": "Toxic Circuit",
        "WALL": (120, 255, 120),
        "PATH": (6, 12, 10),
        "HUD_BG": (16, 32, 24),
        "MENU_BG": (10, 22, 18),
        "PLAYER_COLOR": (180, 255, 180),
        "EXIT_COLOR": (240, 255, 120),
        "TEXT": (220, 245, 220),
        "TRAP_COLOR": (255, 80, 80),
        "BONUS_COLOR": (170, 255, 120),
        "AI_HIGHLIGHT_COLOR": (160, 255, 160),
        "ambient_freq": 160,
        "bg": {"type": "grid", "speed": 0.3, "glow": 0.3},
    },
    {
        "name": "Blueprint Neon",
        "WALL": (70, 160, 255),
        "PATH": (4, 8, 18),
        "HUD_BG": (12, 22, 34),
        "MENU_BG": (8, 16, 26),
        "PLAYER_COLOR": (120, 210, 255),
        "EXIT_COLOR": (90, 255, 170),
        "TEXT": (220, 235, 255),
        "TRAP_COLOR": (255, 90, 110),
        "BONUS_COLOR": (230, 210, 80),
        "AI_HIGHLIGHT_COLOR": (120, 220, 255),
        "ambient_freq": 190,
        "bg": {"type": "grid", "speed": 0.18, "glow": 0.45},
    },
]


class ThemeManager:
    def __init__(self):
        self.index = 0
        self._stars = None
        self._leaves = None

    @property
    def name(self):
        return THEMES[self.index]["name"]

    @property
    def palette(self):
        return THEMES[self.index]

    def next_theme(self):
        self.index = (self.index + 1) % len(THEMES)
        # reset cached bg elements so they re-init per theme
        self._stars = None
        self._leaves = None

    # ---------- Animated Backgrounds ----------
    def draw_background(self, screen, t: float):
        pal = self.palette
        bg = pal["bg"]
        w, h = screen.get_width(), screen.get_height()
        typ = bg["type"]

        # Fill base PATH color
        screen.fill(pal["PATH"])

        if typ == "grid":
            self._bg_grid(screen, t, pal, w, h, bg)
        elif typ == "torch":
            self._bg_torch(screen, t, pal, w, h, bg)
        elif typ == "stars":
            self._bg_stars(screen, t, pal, w, h, bg)
        elif typ == "leaves":
            self._bg_leaves(screen, t, pal, w, h, bg)
        elif typ == "glow":
            self._bg_glow(screen, t, pal, w, h, bg)

    def _alpha_rect(self, screen, color, rect, alpha):
        s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        s.fill((*color, alpha))
        screen.blit(s, rect[:2])

    def _bg_grid(self, screen, t, pal, w, h, bg):
        # Moving neon grid
        grid = 40
        shift = int((t * 60 * bg.get("speed", 0.2)) % grid)
        glow = int(60 + 80 * bg.get("glow", 0.2))
        line = pal["WALL"]
        for x in range(-grid, w + grid, grid):
            pygame.draw.line(screen, line, (x + shift, 0), (x + shift, h), 1)
        for y in range(-grid, h + grid, grid):
            pygame.draw.line(screen, line, (0, y + shift), (w, y + shift), 1)
        self._alpha_rect(screen, pal["WALL"], (0, 0, w, h), glow // 8)

    # The other background styles are kept in case you ever want them again,
    # but none of the current themes use them.

    def _bg_torch(self, screen, t, pal, w, h, bg):
        flick = 0.5 + 0.5 * math.sin(t * 4.0 * bg.get("speed", 1.0))
        r = int(140 + 60 * flick)
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 160, 60, 60), (int(w * 0.25), int(h * 0.35)), r)
        pygame.draw.circle(
            s,
            (255, 120, 40, 40),
            (int(w * 0.75), int(h * 0.55)),
            int(r * 0.9),
        )
        screen.blit(s, (0, 0))

    def _bg_stars(self, screen, t, pal, w, h, bg):
        count = bg.get("count", 80)
        speed = bg.get("speed", 12.0)
        if self._stars is None:
            rnd = random.Random(42)
            self._stars = [
                (rnd.randrange(w), rnd.randrange(h), rnd.random() * 2 + 0.5)
                for _ in range(count)
            ]
        for i, (sx, sy, sz) in enumerate(self._stars):
            dy = (t * speed * sz) % h
            y = int((sy + dy) % h)
            pygame.draw.circle(screen, (220, 220, 255), (int(sx), y), max(1, int(sz)))
        neb = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(
            neb,
            (120, 60, 200, 40),
            (int(w * 0.3), int(h * 0.3)),
            int(min(w, h) * 0.35),
        )
        pygame.draw.circle(
            neb,
            (60, 120, 200, 30),
            (int(w * 0.7), int(h * 0.6)),
            int(min(w, h) * 0.45),
        )
        screen.blit(neb, (0, 0))

    def _bg_leaves(self, screen, t, pal, w, h, bg):
        count = bg.get("count", 30)
        speed = bg.get("speed", 10.0)
        if self._leaves is None:
            rnd = random.Random(99)
            self._leaves = [
                (rnd.randrange(w), rnd.randrange(h), rnd.randint(30, 70))
                for _ in range(count)
            ]
        for i, (lx, ly, r) in enumerate(self._leaves):
            y = int((ly + t * speed * (0.5 + (i % 5) * 0.1)) % h)
            x = int((lx + math.sin((y + i) * 0.01) * 10) % w)
            pygame.draw.circle(screen, (90, 180, 90, 24), (x, y), r)

    def _bg_glow(self, screen, t, pal, w, h, bg):
        pulse = 0.4 + 0.3 * math.sin(t * 2.0 * bg.get("speed", 0.6))
        rad = int(min(w, h) * (0.45 + 0.1 * pulse))
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(s, (*pal["PLAYER_COLOR"], 40), (w // 2, h // 2), rad)
        screen.blit(s, (0, 0))
