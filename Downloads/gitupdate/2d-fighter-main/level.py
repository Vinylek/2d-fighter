import pygame as py
import sys
from settings import *
from sprites import Player
from bot import Bot
from effects import HealthBar, BloodParticle, DustParticle, HitEffect

BAR_W = 200
BAR_H = 16
BAR_MARGIN = 8


class Level:
    def __init__(self, display, graphics):
        self.display = display
        self.graphics = graphics
        self.state = MENU

        self._font_large = py.font.SysFont('Arial', 22, bold=True)
        self._font_med   = py.font.SysFont('Arial', 12)
        self._font_small = py.font.SysFont('Arial', 10)

        self._setup_game()

    # ------------------------------------------------------------------
    def _setup_game(self):
        self.particles   = []
        self.hit_effects = []
        self.round_timer = 90.0
        self.winner      = None
        self.end_delay   = 0.0

        input_keys = {
            'right':    py.K_d,
            'left':     py.K_q,
            'jump':     py.K_SPACE,
            'punch':    py.K_a,
            'kick_mod': py.K_c,
            'up':       py.K_UP,
            'dash':     py.K_LSHIFT,
        }
        self.player = Player((80, 60), self.graphics['player1'], input_keys)
        self.bot    = Bot((D_WIDTH - 130, 60), self.graphics['player1'])

        self.player.opponent = self.bot
        self.bot.opponent    = self.player

        self.p1_bar = HealthBar((BAR_MARGIN, BAR_MARGIN), 100, BAR_W, BAR_H, align='left')
        self.p2_bar = HealthBar((D_WIDTH - BAR_W - BAR_MARGIN, BAR_MARGIN), 100, BAR_W, BAR_H, align='right')

    # ------------------------------------------------------------------
    def _events(self):
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit(); sys.exit()
            elif event.type == py.KEYDOWN:
                if event.key == py.K_ESCAPE:
                    py.quit(); sys.exit()
                elif event.key == py.K_RETURN:
                    if self.state == MENU:
                        self.state = PLAYING
                    elif self.state == GAME_OVER:
                        self._setup_game()
                        self.state = PLAYING

    # ------------------------------------------------------------------
    def _spawn_particles(self, pos, n, kind):
        for _ in range(n):
            if kind == 'blood':
                self.particles.append(BloodParticle(pos))
            elif kind == 'dust':
                self.particles.append(DustParticle(pos))

    def _check_hits(self):
        if self.player.check_hit():
            hit_pos = self.bot.hitbox.midleft if self.player.facing == 'right' else self.bot.hitbox.midright
            self._spawn_particles(self.bot.hitbox.center, 5, 'blood')
            self.hit_effects.append(HitEffect(hit_pos))

        if self.bot.check_hit():
            hit_pos = self.player.hitbox.midleft if self.bot.facing == 'right' else self.player.hitbox.midright
            self._spawn_particles(self.player.hitbox.center, 5, 'blood')
            self.hit_effects.append(HitEffect(hit_pos))

    # ------------------------------------------------------------------
    def _draw_background(self):
        self.display.fill(BG_COLOR)
        # Simple two-tone arena floor
        py.draw.rect(self.display, FLOOR_COLOR, (0, D_HEIGHT - 28, D_WIDTH, 28))
        py.draw.line(self.display, (75, 65, 85), (0, D_HEIGHT - 28), (D_WIDTH, D_HEIGHT - 28), 2)

    def _draw_ui(self):
        # Player label + bar
        name1 = self._font_small.render("PLAYER 1", True, WHITE)
        self.display.blit(name1, (BAR_MARGIN, BAR_MARGIN + BAR_H + 2))
        self.p1_bar.render(self.display)

        # Bot label + bar
        name2 = self._font_small.render("BOT", True, WHITE)
        self.display.blit(name2, (D_WIDTH - BAR_MARGIN - name2.get_width(), BAR_MARGIN + BAR_H + 2))
        self.p2_bar.render(self.display)

        # Round timer (centre top)
        secs = max(0, int(self.round_timer))
        t_surf = self._font_med.render(str(secs), True, WHITE)
        cx = D_WIDTH // 2 - t_surf.get_width() // 2
        bg_r = py.Rect(cx - 8, BAR_MARGIN - 1, t_surf.get_width() + 16, t_surf.get_height() + 2)
        py.draw.rect(self.display, UI_BG, bg_r, border_radius=3)
        self.display.blit(t_surf, (cx, BAR_MARGIN))

        # Controls hint
        hint = self._font_small.render(
            "Q/D: move   SPC: jump   A: punch   A+↑: uppercut   C+↑: kick   C+SPC: jump kick   SHIFT: dash",
            True, (120, 120, 120))
        self.display.blit(hint, (max(0, D_WIDTH // 2 - hint.get_width() // 2), D_HEIGHT - hint.get_height() - 2))

    def _draw_menu(self):
        self.display.fill((12, 8, 22))

        title = self._font_large.render("MORTAL KOMBAT 2D", True, BLOOD_COLOR1)
        self.display.blit(title, (D_WIDTH // 2 - title.get_width() // 2, 55))

        sub = self._font_med.render("Player  vs  Bot", True, (180, 180, 180))
        self.display.blit(sub, (D_WIDTH // 2 - sub.get_width() // 2, 90))

        controls = [
            ("Q / D",      "Move"),
            ("SPACE",      "Jump"),
            ("A",          "Punch"),
            ("A + ↑",      "Uppercut"),
            ("C + ↑",      "Kick"),
            ("C + SPACE",  "Jump Kick"),
            ("SHIFT",      "Dash attack"),
        ]
        col_x = D_WIDTH // 2 - 80
        for i, (key, desc) in enumerate(controls):
            k_s = self._font_small.render(key, True, (200, 200, 100))
            d_s = self._font_small.render(desc, True, (160, 160, 160))
            y = 120 + i * 16
            self.display.blit(k_s, (col_x, y))
            self.display.blit(d_s, (col_x + 90, y))

        prompt = self._font_med.render("Press  ENTER  to start", True, WHITE)
        self.display.blit(prompt, (D_WIDTH // 2 - prompt.get_width() // 2, D_HEIGHT - 38))

    def _draw_game_over(self):
        overlay = py.Surface((D_WIDTH, D_HEIGHT), py.SRCALPHA)
        overlay.fill((0, 0, 0, 155))
        self.display.blit(overlay, (0, 0))

        label = f"{self.winner} WINS!" if self.winner else "DRAW!"
        txt = self._font_large.render(label, True, BLOOD_COLOR1)
        self.display.blit(txt, (D_WIDTH // 2 - txt.get_width() // 2, D_HEIGHT // 2 - 26))

        sub = self._font_med.render("ENTER — play again     ESC — quit", True, WHITE)
        self.display.blit(sub, (D_WIDTH // 2 - sub.get_width() // 2, D_HEIGHT // 2 + 10))

    # ------------------------------------------------------------------
    def update(self, dt):
        self._events()

        if self.state == MENU:
            self._draw_menu()
            return

        # --- shared background (PLAYING + GAME_OVER) ---
        self._draw_background()

        if self.state == PLAYING:
            self.player.update(dt)
            self.bot.update(dt)

            self.p1_bar.set_health(self.player.health)
            self.p2_bar.set_health(self.bot.health)

            self._check_hits()

            for fighter in (self.player, self.bot):
                if fighter.actions["dash"]["active"] and fighter.on_ground:
                    self._spawn_particles(fighter.hitbox.midbottom, 1, 'dust')

            if self.player.alive and self.bot.alive:
                self.round_timer -= dt

            if not self.player.alive or not self.bot.alive or self.round_timer <= 0:
                self.end_delay += dt
                if self.end_delay >= 1.5:
                    if not self.player.alive and not self.bot.alive:
                        self.winner = None
                    elif not self.player.alive:
                        self.winner = "BOT"
                    elif not self.bot.alive:
                        self.winner = "PLAYER"
                    else:
                        if self.player.health > self.bot.health:
                            self.winner = "PLAYER"
                        elif self.bot.health > self.player.health:
                            self.winner = "BOT"
                        else:
                            self.winner = None
                    self.state = GAME_OVER

        # Render fighters
        self.bot.render(self.display)
        self.player.render(self.display)

        # Particles
        for p in self.particles.copy():
            dead = p.update(dt)
            p.render(self.display)
            if dead:
                self.particles.remove(p)

        # Hit flashes
        for h in self.hit_effects.copy():
            if h.update(dt):
                self.hit_effects.remove(h)
            else:
                h.render(self.display)

        self._draw_ui()

        if self.state == GAME_OVER:
            self._draw_game_over()
