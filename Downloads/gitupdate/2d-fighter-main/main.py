import pygame as py
from settings import *
from level import Level
from support import get_player_animation 
py.init()


SCREEN = py.display.set_mode((WIDTH, HEIGHT))
py.display.set_caption('Mortal Kombat 2D')


class Game:
    def __init__(self):
        self.display = py.Surface((D_WIDTH, D_HEIGHT))
        self.clock = py.time.Clock()

        self.graphics = {
            "player1": get_player_animation(),
        }
        self.level = Level(self.display, self.graphics)

    def run(self):
        while True:
            dt = self.clock.tick(FPS)/1000
            self.level.update(dt)
            SCREEN.blit(py.transform.scale(self.display, (WIDTH, HEIGHT)), (0, 0))
            py.display.update()


if __name__ == '__main__':
    game = Game()
    game.run()