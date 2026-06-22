import pygame as py, sys
from settings import *
from sprites import Player
from effects import HealthBar, BloodParticle, DustParticle

class Level:
    def __init__(self, display, graphics):
        self.display = display
        self.graphics = graphics

        self.particles = []
        input_keys = {'right': py.K_d, "left": py.K_q, "jump": py.K_SPACE, "dash": py.K_LSHIFT}
        self.player = Player((100, 100), self.graphics['player1'], input_keys)

        self.health_bar = HealthBar((10, 10), 100, BLOOD_COLOR2, 200, 20)

    def events(self):
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                sys.exit()
            elif event.type == py.KEYDOWN:
                if event.key == py.K_ESCAPE:
                    py.quit()
                    sys.exit()
                elif event.key == py.K_e:
                    self.create_particles(self.player.rect.center, 10, 'blood')
                    self.health_bar.update(10)

    def create_particles(self,pos, n=10, type='blood'):
        for _ in range(n):
            if type == 'blood':
                self.particles.append(BloodParticle(pos))
            elif type == 'dust':
                self.particles.append(DustParticle(pos))

    def update(self, dt):
        self.events()
        self.display.fill(BG_COLOR)

        self.player.update(dt)
        self.player.render(self.display)

        if self.player.actions["dash"]["active"] and self.player.on_ground:
            self.create_particles(self.player.hitbox.midbottom, 1, 'dust')

        for particle in self.particles.copy():
            if particle.update(dt):
                self.particles.remove(particle)
            particle.render(self.display)
        
        self.health_bar.render(self.display)
