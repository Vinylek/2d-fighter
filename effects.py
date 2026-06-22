import pygame as py 
from settings import *
from random import randint, random, choice


class Particle:
    def __init__(self, center_pos, vel, acc, colors, size, can_collide = True, lifetime = 5000, alpha_decreasing = False) -> None:
        self.pos = py.Vector2(center_pos)
        self.vel = py.Vector2(vel)
        self.acc = py.Vector2(acc)
        self.lifetime = lifetime
        self.timer = 0

        self.size = size
        self.surf = py.Surface((self.size, self.size))
        self.surf.fill(choice(colors))
        self.rect = self.surf.get_rect(center=self.pos)

        self.alpha = 255
        self.alpha_decreasing = alpha_decreasing

        self.can_collide = can_collide

    def ver_collide(self):
        if self.pos.y >= D_HEIGHT:
            self.vel.y *= -1
            self.acc.y *= 2.5 + self.size/10
            self.vel.x *= 0.9
            self.pos.y = D_HEIGHT
            

    def update(self, dt):
        self.vel += self.acc
        self.pos += self.vel
        if self.can_collide:
            self.ver_collide()        
        self.rect.center = self.pos

        self.timer += dt*1000
        if self.timer >= self.lifetime:
            return True
    
    def render(self, display):
        if self.alpha_decreasing:
            self.alpha -= self.lifetime/255
            self.surf.set_alpha(self.alpha)
        display.blit(self.surf, self.rect.topleft)


class BloodParticle(Particle):
    def __init__(self, center_pos):
        super().__init__(center_pos, (randint(-5,5),randint(-5,5)), (0, 0.3), [BLOOD_COLOR1, BLOOD_COLOR2, BLOOD_COLOR3], randint(5, 10), True, 5000)


class DustParticle(Particle):
    def __init__(self, center_pos):
        super().__init__(center_pos, (randint(-2,2),randint(-2,2)), (0, 0.1), [DUST_COLOR1, DUST_COLOR2], randint(5, 10), False, 3000, alpha_decreasing=True)

class HealthBar:
    def __init__(self, pos, max_health, color, width, height) -> None:
        self.pos = pos
        self.max_health = max_health
        self.health = max_health
        self.color = color
        self.width = width
        self.height = height        
    
    def update(self, value):
        self.health -= value
        if self.health <= 0:
            self.health = 0
        elif self.health >= self.max_health:
            self.health = self.max_health

    def render(self, display):
        py.draw.rect(display, self.color, (self.pos[0], self.pos[1], self.width, self.height))
        py.draw.rect(display, BLOOD_COLOR1, (self.pos[0], self.pos[1], self.width*(self.health/self.max_health), self.height))
    
    def get_health(self):
        return self.health