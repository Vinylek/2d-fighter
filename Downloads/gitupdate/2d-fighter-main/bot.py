import pygame as py
import random
from sprites import Player
from settings import *


class Bot(Player):
    def __init__(self, pos, anim):
        # Dummy keys — Bot.get_input() never reads keyboard
        input_key = {
            'right': py.K_F1, 'left': py.K_F2, 'jump': py.K_F3,
            'punch': py.K_F4, 'kick_mod': py.K_F5, 'up': py.K_F6, 'dash': py.K_F7,
        }
        super().__init__(pos, anim, input_key)
        self.facing = 'left'

        self._decision_t = 0.0
        self._decision_interval = 0.4
        self._ai_move_x = 0
        self._ai_action_queued = None

    # ------------------------------------------------------------------
    def get_input(self):
        """AI brain — replaces keyboard input."""
        if not self.opponent or not self.opponent.alive:
            self.dir.x = 0
            return

        self.dir.x = self._ai_move_x

        if self._ai_action_queued:
            action = self._ai_action_queued
            self._ai_action_queued = None

            if action == 'jump' and self.on_ground:
                self.dir.y = self.jump_force
                self.on_ground = False
            elif action in ('punch1', 'punch2', 'kick') and not self.actions[action]["cooldown"].active:
                self.start_action(action)
            elif action == 'jump_kick' and not self.actions["jump_kick"]["cooldown"].active and self.on_ground:
                self.dir.y = self.jump_force
                self.on_ground = False
                self.start_action("jump_kick")
            elif action == 'dash' and not self.actions["dash"]["cooldown"].active:
                self.start_action("dash")
                dx = self.opponent.hitbox.centerx - self.hitbox.centerx
                spd = self.actions["dash"]["speed"]
                self._ai_move_x = spd if dx > 0 else -spd
                self.dir.x = self._ai_move_x

    def _decide(self):
        if not self.opponent:
            return
        dx = self.opponent.hitbox.centerx - self.hitbox.centerx
        dist = abs(dx)
        direction = 1 if dx > 0 else -1

        if dist > 160:
            self._ai_move_x = direction
        elif dist < 50:
            r = random.random()
            if r < 0.65:
                self._ai_move_x = 0
                self._ai_action_queued = random.choice(['punch1', 'punch2', 'kick'])
            else:
                self._ai_move_x = -direction  # retreat
        else:
            r = random.random()
            if r < 0.35:
                self._ai_move_x = direction
            elif r < 0.68:
                self._ai_move_x = 0
                self._ai_action_queued = random.choice(
                    ['punch1', 'punch2', 'kick', 'jump_kick', 'dash'])
            elif r < 0.82:
                self._ai_move_x = -direction  # retreat
            else:
                self._ai_move_x = 0
                if random.random() < 0.45:
                    self._ai_action_queued = 'jump'

        self._decision_interval = random.uniform(0.25, 0.55)

    # ------------------------------------------------------------------
    def update(self, dt):
        self._decision_t += dt
        if self._decision_t >= self._decision_interval:
            self._decision_t = 0.0
            self._decide()
        super().update(dt)
