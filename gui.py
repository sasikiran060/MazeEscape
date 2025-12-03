# Stage 1 – Lightweight reusable GUI components for Maze Escape v7
# Pure Pygame, theme-aware, no external dependencies

import pygame, math, time

# Core button widget
class Button:
    def __init__(self, text, center, size, font, colors, action=None):
        self.text = text
        self.center = center
        self.w, self.h = size
        self.font = font
        self.colors = colors  # dict: {base, hover, text}
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.action = action
        self.hover = False
        self.pulse = 0.0  # click animation strength
        self.clicked = False

    def update(self, mouse, click):
        self.hover = self.rect.collidepoint(mouse)
        if self.hover and click:
            self.clicked = True
            self.pulse = 1.0
            if self.action:
                self.action()
        # decay pulse
        self.pulse *= 0.9

    def draw(self, surf):
        base = self.colors["base"]
        hover = self.colors["hover"]
        mix = hover if self.hover else base
        col = [min(255, int(mix[i] + self.pulse * 40)) for i in range(3)]
        # rounded rect background
        pygame.draw.rect(surf, col, self.rect, border_radius=10)
        # soft border glow
        if self.hover or self.pulse > 0.1:
            glow = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*col, 60), glow.get_rect(), border_radius=10)
            surf.blit(glow, self.rect.topleft)
        # label
        label = self.font.render(self.text, True, self.colors["text"])
        surf.blit(label, label.get_rect(center=self.rect.center))

# HUD Panel + IconLabel
class Panel:
    def __init__(self, rect, color, alpha=180):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.alpha = alpha

    def draw(self, surf):
        s = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        s.fill((*self.color, self.alpha))
        pygame.draw.rect(s, (*self.color, self.alpha), s.get_rect(), border_radius=12)
        surf.blit(s, self.rect.topleft)

class IconLabel:
    def __init__(self, icon, pos, font, color):
        self.icon = icon
        self.pos = pos
        self.font = font
        self.color = color
        self.text = ""

    def set_text(self, text): self.text = text

    def draw(self, surf):
        label = self.font.render(f"{self.icon} {self.text}", True, self.color)
        surf.blit(label, self.pos)

# Fade transition (for later Stage C)
class FadeTransition:
    def __init__(self, duration=1.0, color=(0, 0, 0)):
        self.active = False
        self.start_time = 0
        self.duration = duration
        self.color = color

    def trigger(self):
        self.active = True
        self.start_time = time.time()

    def draw(self, surf):
        if not self.active:
            return False
        t = (time.time() - self.start_time) / self.duration
        if t >= 1:
            self.active = False
            return False
        alpha = int(255 * (1 - t))
        s = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        s.fill((*self.color, alpha))
        surf.blit(s, (0, 0))
        return True
