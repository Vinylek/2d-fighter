import pygame as py 
from settings import *


def get_mouse_pos():
    pos = py.mouse.get_pos()
    return pos[0]//RATIO, pos[1]//RATIO

class Timer:
    def __init__(self, cooldown, func=None, *args) -> None:
        self.cooldown = cooldown
        self.timer = 0
        self.active = False

        self.func = func
        self.args = args

    def activate(self):
        self.active = True
        self.timer = 0
    
    def update(self, dt):
        if self.active:
            self.timer += dt * 1000
            if self.timer >= self.cooldown:
                self.active = False
                if self.func:
                    self.func(*self.args)
                
class SpriteSheet:
    def __init__(self, filename) -> None:
        self.sheet = py.image.load(filename).convert_alpha()
        self.width, self.height = self.sheet.get_size()
    
    def get_sprite(self, x, y, w, h, colorkey = BLACK):
        surf = py.Surface((w, h))
        surf.blit(self.sheet, (0, 0), (x, y, w, h))
        surf.set_colorkey(colorkey)
        return surf
    
def get_spritesheet(filename, rows, cols, colorkey = BLACK, has_shadow=False):
    sheet = SpriteSheet(filename)
    if not has_shadow:
        w = sheet.width//cols
        h = sheet.height//rows
        sprites = []
        for y in range(rows):
            for x in range(cols):
                sprite = sheet.get_sprite(x*w, y*h, w, h, colorkey)
                sprites.append(sprite)
        return sprites
    else:
        # Row 0: Sprite, Row 1: Shadow, 8 pixels between sprite and shadow, 4 pixels between each column
        w = (sheet.width-((cols-1)*4))//cols
        h = (sheet.height-8)//rows
        sprites = {"sprite": [], "shadow": []}
        for y in range(rows//2):
            for x in range(cols):
                sprite = sheet.get_sprite(x*(w+4), y*h, w, h, colorkey)
                shadow = sheet.get_sprite(x*(w+4), y*h+h+8, w, h, colorkey)
                sprites["sprite"].append(sprite)
                sprites["shadow"].append(shadow)
        return sprites

def get_player_animation():
    # (filename, rows, cols) — key is the action/status name used in code
    anim_info = {
        "idle":      ("idle",      2, 7),
        "walk":      ("walk",      2, 9),
        "jump":      ("jump",      2, 1),
        "kick":      ("kick3",     2, 10),
        "jump_kick": ("jump_kick", 2, 5),
        "dash":      ("jump_roll", 2, 7),
        "punch1":    ("punch1",    2, 5),
        "punch2":    ("punch2",    2, 5),
    }
    anim = {}
    for anim_name, (file_name, rows, cols) in anim_info.items():
        anim[anim_name] = get_spritesheet(
            f'graphics/{file_name}.png', rows, cols,
            colorkey="#a5e7ff", has_shadow=True
        )
    return anim
