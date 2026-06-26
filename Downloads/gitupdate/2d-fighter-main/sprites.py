import pygame as py
from settings import *
from support import Timer


class Player:
    def __init__(self, pos, anim, input_key) -> None:
        # ANIMATION
        self.anim = anim
        self.facing = 'right'
        self.status = 'idle'
        self.frame = 0.0
        self.surf = self.anim[self.status]["sprite"][0]
        self.shadow = self.anim[self.status]["shadow"][0]
        self.rect = self.surf.get_frect(topleft=pos)
        self.hitbox = self.rect.inflate(-150, -70)

        # HEALTH
        self.max_health = 100
        self.health = 100
        self.alive = True
        self.hurt_timer = Timer(300)

        # MOVEMENT
        self.dir = py.Vector2(0, 0)
        self.speed = 2.5
        self.jump_force = -5
        self.gravity = 0.3
        self.on_ground = False
        self.input_key = input_key

        # COMBAT
        self.opponent = None
        self.hit_dealt = False

        self.actions = {
            "dash": {
                "active": False,
                "timer": Timer(400, self.end_action, "dash"),
                "speed": 3.25,
                "cooldown": Timer(1000),
                "anim_speed": 12,
            },
            "kick": {
                "active": False,
                "timer": Timer(600, self.end_action, "kick"),
                "cooldown": Timer(200),
                "anim_speed": 12,
            },
            "punch1": {
                "active": False,
                "timer": Timer(400, self.end_action, "punch1"),
                "cooldown": Timer(200),
                "anim_speed": 13.5,
            },
            "punch2": {
                "active": False,
                "timer": Timer(400, self.end_action, "punch2"),
                "cooldown": Timer(200),
                "anim_speed": 13.5,
            },
            "jump_kick": {
                "active": False,
                "timer": Timer(400, self.end_action, "jump_kick"),
                "cooldown": Timer(200),
                "anim_speed": 13.5,
            },
        }

    # ------------------------------------------------------------------
    # Combat
    # ------------------------------------------------------------------
    def get_attack_rect(self):
        active = None
        for a in self.actions:
            if self.actions[a]["active"]:
                active = a
                break
        if not active:
            return None

        reach = {'punch1': 36, 'punch2': 44, 'kick': 32, 'jump_kick': 50, 'dash': 62}
        r = py.Rect(0, 0, reach.get(active, 36), self.hitbox.height)
        if self.facing == 'right':
            r.left = self.hitbox.right - 8
        else:
            r.right = self.hitbox.left + 8
        r.centery = self.hitbox.centery
        return r

    def check_hit(self):
        """Return True if this attack landed on the opponent this frame."""
        if not self.alive or self.hit_dealt:
            return False
        if not self.opponent or not self.opponent.alive:
            return False

        active = None
        for a in self.actions:
            if self.actions[a]["active"]:
                active = a
                break
        if not active:
            return False

        t = self.actions[active]["timer"]
        ratio = t.timer / t.cooldown if t.cooldown else 0
        if not (0.18 <= ratio <= 0.85):
            return False

        atk_rect = self.get_attack_rect()
        if atk_rect and atk_rect.colliderect(self.opponent.hitbox):
            dmg = DAMAGE.get(active, 10)
            if self.opponent.take_damage(dmg):
                self.hit_dealt = True
                return True
        return False

    def take_damage(self, amount):
        if not self.alive or self.hurt_timer.active:
            return False
        self.health = max(0, self.health - amount)
        self.hurt_timer.activate()
        if self.health <= 0:
            self.alive = False
        return True

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def render(self, display):
        display.blit(self.shadow, (self.rect.x, D_HEIGHT - 22))
        # Flicker every 50 ms during hurt (works with colorkey surfaces; no tint artefact)
        if self.hurt_timer.active and int(self.hurt_timer.timer / 50) % 2 == 1:
            return
        display.blit(self.surf, self.rect.topleft)

    def animate(self, dt):
        status = self.status if self.status in self.anim else 'idle'
        anim_list = self.anim[status]
        anim_speed = 12
        if self.status in self.actions:
            anim_speed = self.actions[self.status]["anim_speed"]

        self.frame += dt * anim_speed
        if self.frame >= len(anim_list["sprite"]):
            self.frame = 0.0

        flip_x = (self.facing == 'left')
        idx = int(self.frame)
        self.surf = py.transform.flip(anim_list["sprite"][idx], flip_x, False)
        self.shadow = py.transform.flip(anim_list["shadow"][idx], flip_x, False)

    def face_opponent(self):
        if self.opponent:
            self.facing = 'right' if self.opponent.hitbox.centerx > self.hitbox.centerx else 'left'

    # ------------------------------------------------------------------
    # State / input
    # ------------------------------------------------------------------
    def get_status(self):
        prev = self.status
        if not self.alive:
            self.status = 'idle'
            return

        is_action = any(self.actions[a]["active"] for a in self.actions)

        if is_action:
            for a in self.actions:
                if self.actions[a]["active"]:
                    self.status = a
                    break
        else:
            if self.dir.x != 0:
                self.status = 'walk'
                self.facing = 'right' if self.dir.x > 0 else 'left'
            else:
                self.status = 'idle'
                self.face_opponent()

            if self.dir.y < 0:
                self.status = 'jump'

        if prev != self.status:
            self.frame = 0.0

    def get_input(self):
        keys = py.key.get_pressed()
        ik = self.input_key

        if keys[ik['right']]:
            self.dir.x = 1
        elif keys[ik['left']]:
            self.dir.x = -1
        else:
            self.dir.x = 0

        if keys[ik['kick_mod']] and keys[ik['up']] and self.on_ground and not self.actions["kick"]["cooldown"].active:
            self.start_action("kick")
        elif keys[ik['kick_mod']] and keys[ik['jump']] and self.on_ground and not self.actions["jump_kick"]["cooldown"].active:
            self.dir.y = self.jump_force
            self.on_ground = False
            self.start_action("jump_kick")
        elif keys[ik['punch']] and keys[ik['up']] and not self.actions["punch2"]["cooldown"].active:
            self.start_action("punch2")
        elif keys[ik['punch']] and not self.actions["punch1"]["cooldown"].active:
            self.start_action("punch1")
        elif keys[ik['jump']] and self.on_ground:
            self.dir.y = self.jump_force
            self.on_ground = False
        elif keys[ik['dash']] and not self.actions["dash"]["cooldown"].active:
            self.start_action("dash")
            spd = self.actions["dash"]["speed"]
            self.dir.x = spd if self.facing == 'right' else -spd

    # ------------------------------------------------------------------
    # Physics
    # ------------------------------------------------------------------
    def hor_collide(self):
        if self.hitbox.left < 0:
            self.hitbox.left = 0
        elif self.hitbox.right > D_WIDTH:
            self.hitbox.right = D_WIDTH

    def ver_collide(self):
        if self.hitbox.bottom >= D_HEIGHT:
            self.hitbox.bottom = D_HEIGHT
            self.on_ground = True

        if self.on_ground and self.dir.y < self.gravity:
            self.on_ground = False

        if self.on_ground:
            self.dir.y = 0

    def move(self, dt):
        self.hitbox.x += self.dir.x * self.speed
        self.hor_collide()
        self.dir.y = min(self.dir.y + self.gravity, 5)
        self.hitbox.y += self.dir.y
        self.ver_collide()

    def start_action(self, action):
        self.actions[action]["active"] = True
        self.actions[action]["timer"].activate()
        self.hit_dealt = False

    def end_action(self, action):
        self.actions[action]["active"] = False
        self.actions[action]["cooldown"].activate()
        self.hit_dealt = False

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(self, dt):
        if not self.alive:
            self.dir.y = min(self.dir.y + self.gravity, 5)
            self.hitbox.y += self.dir.y
            self.ver_collide()
            self.rect.center = self.hitbox.center
            self.get_status()
            self.animate(dt)
            return

        self.hurt_timer.update(dt)

        # Cooldowns always tick
        for action in self.actions:
            self.actions[action]["cooldown"].update(dt)

        is_doing_action = False
        for action in self.actions:
            if self.actions[action]["active"]:
                is_doing_action = True
                self.actions[action]["timer"].update(dt)
                if action in ("dash", "jump_kick"):
                    self.move(dt)

        if not is_doing_action:
            self.get_input()
            self.move(dt)

        self.get_status()
        self.animate(dt)
        self.rect.center = self.hitbox.center
