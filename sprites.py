import pygame as py 
from settings import *
from support import Timer

class Player:
    def __init__(self, pos, anim, input_key) -> None:
        self.pos = pos
        
        # ANIMATION
        self.anim = anim
        self.facing = 'right'
        self.status = 'idle'
        self.frame = 0
        self.surf = self.anim[self.status]["sprite"][self.frame]
        self.shadow = self.anim[self.status]["shadow"][self.frame]
        self.rect = self.surf.get_frect(topleft=self.pos)
        self.hitbox = self.rect.inflate(-150, -70)
        
        # MOVEMENT
        self.dir = py.Vector2(0, 0)
        self.speed = 2.5
        self.jump_force = -5
        self.gravity = 0.3
        self.on_ground = False
        self.input_key = input_key
        
        self.actions = {
            "dash": {
                "active": False,
                "timer": Timer(400, self.end_action, "dash"),
                "speed": 3.25,
                "cooldown": Timer(1000),
                "anim_speed": 12
            },
            "kick": {
                "active": False,
                "timer": Timer(600, self.end_action, "kick"),
                "cooldown": Timer(200),
                "anim_speed": 12
            },
            "punch1": {
                "active": False,
                "timer": Timer(400, self.end_action, "punch1"),
                "cooldown": Timer(200),
                "anim_speed": 13.5
            },
            "punch2": {
                "active": False,
                "timer": Timer(400, self.end_action, "punch2"),
                "cooldown": Timer(200),
                "anim_speed": 13.5
            },
            "jump_kick": {
                "active": False,
                "timer": Timer(400, self.end_action, "jump_kick"),
                "cooldown": Timer(200),
                "anim_speed": 13.5
            }
        }

    def render(self, display): # Render the player
        display.blit(self.shadow, (self.rect.x, D_HEIGHT-180))
        display.blit(self.surf, self.rect.topleft)

    def animate(self, dt): # Animate the player
        if self.status in self.anim:
            anim_list = self.anim[self.status]
            anim_speed = 12 if not self.status in self.actions else self.actions[self.status]["anim_speed"]
            self.frame += dt*anim_speed
            if self.frame >= len(anim_list["sprite"]): # If the frame is greater than the length of the animation
                self.frame = 0

            if self.facing == 'left':
                self.surf = py.transform.flip(anim_list["sprite"][int(self.frame)], True, False)
                self.shadow = py.transform.flip(anim_list["shadow"][int(self.frame)], True, False)
            else:
                self.surf = anim_list["sprite"][int(self.frame)]
                self.shadow = anim_list["shadow"][int(self.frame)]

    def get_status(self): # Get the status of the player
        status = self.status

        if self.dir.x != 0:
            self.status = 'walk'
            if self.dir.x > 0:
                self.facing = 'right'
            else:
                self.facing = 'left'
        else:
            self.status = 'idle'

        if self.dir.y < 0:
            self.status = 'jump'
        
        for action in self.actions:
            if self.actions[action]["active"]:
                self.status = action
        
        if status != self.status:
            self.frame = 0

    def get_input(self): # Get the input
        keys = py.key.get_pressed()
        if keys[self.input_key['right']]:
            self.dir.x = 1
        elif keys[self.input_key['left']]:
            self.dir.x = -1
        else:
            self.dir.x = 0

        
        if keys[py.K_c] and keys[py.K_UP] and self.on_ground and not self.actions["kick"]["cooldown"].active: # Kick
            self.start_action("kick")
        elif keys[py.K_c] and keys[py.K_SPACE] and self.on_ground and not self.actions["jump_kick"]["cooldown"].active: # Jump kick
            self.dir.y = self.jump_force
            self.on_ground = False
            self.start_action("jump_kick")
        elif keys[py.K_a] and keys[py.K_UP] and not self.actions["punch2"]["cooldown"].active: # Punch
            self.start_action("punch2")
        elif keys[py.K_a] and not self.actions["punch1"]["cooldown"].active: # Punch
            self.start_action("punch1")
        elif keys[py.K_SPACE] and self.on_ground: # Jump
            self.dir.y = self.jump_force
            self.on_ground = False
        elif keys[py.K_DOWN] and not self.actions["dash"]["cooldown"].active: # Dash
            self.start_action("dash")
            if self.facing == 'right':
                self.dir.x = self.actions["dash"]["speed"]
            else:
                self.dir.x = -self.actions["dash"]["speed"]

    def hor_collide(self, collide_list = []): # Horizontal collision
        for tile in collide_list:
            if self.hitbox.colliderect(tile):
                if self.dir.x > 0:
                    self.hitbox.right = tile.left
                elif self.dir.x < 0:
                    self.hitbox.left = tile.right
        
        if self.hitbox.left < 0:
            self.hitbox.left = 0
        elif self.hitbox.right > D_WIDTH:
            self.hitbox.right = D_WIDTH

    def ver_collide(self, collide_list = [], max_height = D_HEIGHT): # Vertical collision (with the ground)
        for tile in collide_list:
            if self.hitbox.colliderect(tile):
                if self.dir.y > 0:
                    self.hitbox.bottom = tile.top
                    self.on_ground = True
                elif self.dir.y < 0:
                    self.hitbox.top = tile.bottom

        if self.hitbox.bottom > max_height:
            self.hitbox.bottom = max_height
            self.on_ground = True
        
        if self.on_ground and self.dir.y < self.gravity:
            self.on_ground = False
        
        if self.on_ground:
            self.dir.y = 0

    def move(self, dt): # TODO: Change movement speed to be based on delta time
        self.hitbox.x += self.dir.x*self.speed
        self.hor_collide()
        self.dir.y = min(self.dir.y + self.gravity, 5)
        self.hitbox.y += self.dir.y
        self.ver_collide()  

    def start_action(self, action):
        self.actions[action]["active"] = True
        self.actions[action]["timer"].activate()

    def end_action(self, action):
        self.actions[action]["active"] = False
        self.actions[action]["cooldown"].activate()

    def update(self, dt):  # Update the player
        self.get_status()
        self.animate(dt)
        
        is_doing_action = False
        for action in self.actions:
            if self.actions[action]["active"]:
                is_doing_action = True
                self.actions[action]["timer"].update(dt)

                if action in ["dash", "jump_kick"]:
                    self.move(dt)
                    

        if not is_doing_action:   
            self.get_input()
            for action in self.actions:
                self.actions[action]["cooldown"].update(dt)
            self.move(dt)

        self.rect.center = self.hitbox.center









