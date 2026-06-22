# 2D Fighter

A 2D fighting game with frame-based animation, a physics engine, and a particle system. Features punch and kick combos, dashing, jump attacks, and blood/dust particle effects.

## Features

- **Animation system** — frame-based sprite animation with directional flipping and shadow rendering
- **Physics engine** — gravity, jumping, ground collision, and velocity-based movement
- **Combo system** — punch variants, kick, jump kick, and dash attack with per-move cooldown timers
- **Particle effects** — physics-based blood and dust particles with velocity, acceleration, and bounce
- **Health bar** — dynamic HP display with visual feedback on hit

## Controls

| Input | Action |
|---|---|
| Q / D | Move left / right |
| Space | Jump |
| Shift | Dash |
| A | Punch |
| C + Up | Kick |
| C + Space | Jump kick |
| Down | Dash attack |

## Installation

```bash
pip install pygame-ce
python main.py
```

## Technical Highlights

- Action cooldown system with independent timers per move
- Particle pool with gravity, bounce, and decay simulation
- Sprite sheet parsing for multi-state character animation
