import pygame as py
from settings import *
from random import randint, choice


class Particle:
    def __init__(self, center_pos, vel, acc, colors, size,
                 can_collide=True, lifetime=5000, alpha_decreasing=False):
        self.pos = py.Vector2(center_pos)
        self.vel = py.Vector2(vel)
        self.acc = py.Vector2(acc)
        self.lifetime = lifetime
        self.timer = 0
        self.size = size
        self.surf = py.Surface((self.size, self.size))
        self.surf.fill(choice(colors))
        self.rect = self.surf.get_rect(center=self.pos)
        self.alpha = 255.0
        self.alpha_decreasing = alpha_decreasing
        self.can_collide = can_collide

    def ver_collide(self):
        if self.pos.y >= D_HEIGHT:
            self.vel.y *= -1
            self.acc.y *= 2.5 + self.size / 10
            self.vel.x *= 0.9
            self.pos.y = D_HEIGHT

    def update(self, dt):
        self.vel += self.acc
        self.pos += self.vel
        if self.can_collide:
            self.ver_collide()
        self.rect.center = self.pos
        self.timer += dt * 1000
        return self.timer >= self.lifetime

    def render(self, display):
        if self.alpha_decreasing:
            self.alpha = max(0.0, self.alpha - self.lifetime / 255)
            self.surf.set_alpha(int(self.alpha))
        display.blit(self.surf, self.rect.topleft)


class BloodParticle(Particle):
    def __init__(self, center_pos):
        super().__init__(center_pos,
                         (randint(-5, 5), randint(-5, 5)), (0, 0.3),
                         [BLOOD_COLOR1, BLOOD_COLOR2, BLOOD_COLOR3],
                         randint(5, 10), True, 5000)


class DustParticle(Particle):
    def __init__(self, center_pos):
        super().__init__(center_pos,
                         (randint(-2, 2), randint(-2, 2)), (0, 0.1),
                         [DUST_COLOR1, DUST_COLOR2],
                         randint(5, 10), False, 3000, alpha_decreasing=True)


class HitEffect:
    def __init__(self, pos):
        self.pos = py.Vector2(pos)
        self.lifetime = 220
        self.timer = 0.0
        self.radius = 2

    def update(self, dt):
        self.timer += dt * 1000
        self.radius = int(2 + (self.timer / self.lifetime) * 14)
        return self.timer >= self.lifetime

    def render(self, display):
        alpha = int(255 * max(0, 1 - self.timer / self.lifetime))
        size = self.radius * 2 + 6
        surf = py.Surface((size, size), py.SRCALPHA)
        cx = size // 2
        py.draw.circle(surf, (255, 220, 80, alpha), (cx, cx), self.radius, 3)
        display.blit(surf, (int(self.pos.x) - cx, int(self.pos.y) - cx))


class HealthBar:
    def __init__(self, pos, max_health, width=200, height=18, align='left'):
        self.pos = pos
        self.max_health = max_health
        self.health = float(max_health)
        self.width = width
        self.height = height
        self.align = align

    def set_health(self, value):
        self.health = max(0.0, min(float(self.max_health), float(value)))

    def update(self, value):
        self.set_health(self.health - value)

    def render(self, display):
        ratio = self.health / self.max_health
        color = HEALTH_GREEN if ratio > 0.6 else (HEALTH_YELLOW if ratio > 0.3 else HEALTH_RED)

        # Background
        py.draw.rect(display, UI_BG, (*self.pos, self.width, self.height))

        # Health fill
        fill_w = int(self.width * ratio)
        if fill_w > 0:
            if self.align == 'left':
                py.draw.rect(display, color, (self.pos[0], self.pos[1], fill_w, self.height))
            else:
                fill_x = self.pos[0] + self.width - fill_w
                py.draw.rect(display, color, (fill_x, self.pos[1], fill_w, self.height))

        # Border
        py.draw.rect(display, (80, 80, 80), (*self.pos, self.width, self.height), 1)

    def get_health(self):
        return self.health
