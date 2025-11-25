"""Core constant definitions for Doodle Jump game.
Separated to allow clean imports from test modules.
"""

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Physics constants
GRAVITY = 0.3          # Pixels per frame^2 downward acceleration (reduced for floating effect)
JUMP_POWER = -25       # Upward velocity applied on a standard jump (negative = up, increased for higher jumps)
DOODLER_SPEED = 6      # Horizontal movement speed in pixels per frame

__all__ = [
	'SCREEN_WIDTH', 'SCREEN_HEIGHT', 'GRAVITY', 'JUMP_POWER', 'DOODLER_SPEED'
]
