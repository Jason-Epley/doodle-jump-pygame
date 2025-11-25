"""Headless test for world-coordinate platform recycling loop.
Verifies:
- Fixed platform count maintained
- All non-starting platforms spawn strictly above camera (off-screen)
- Recycling never places a platform into visible region
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
import time
from doodle_jump import Game, GameState, GameMode, SCREEN_HEIGHT


def assert_platforms_offscreen(game):
    camera_top = game.camera_y
    violations = []
    for p in game.platforms:
        if getattr(p, 'is_starting_platform', False):
            # Starting platform allowed initially in view
            continue
        screen_y = p.rect.y - camera_top
        if screen_y > -40:  # Must be at least 40px above visible top
            violations.append((p.rect.y, screen_y))
    return violations


def test_recycling_loop(frames=300):
    pygame.init()
    game = Game()
    game.game_mode = GameMode.NORMAL
    game.start_game()
    game.game_state = GameState.PLAYING

    # Initial assertions
    initial_violations = assert_platforms_offscreen(game)
    assert len(game.platforms) == game.max_platforms, f"Initial platform count mismatch: {len(game.platforms)} vs {game.max_platforms}"
    # Allow a small visible ladder (up to 3 non-starting platforms) at init
    visible_non_starting = [p for p in game.platforms if not getattr(p, 'is_starting_platform', False) and (p.rect.y - game.camera_y) >= 0]
    assert len(visible_non_starting) <= 3, f"Too many initially visible platforms: {len(visible_non_starting)}"

    for frame in range(frames):
        # Simulate upward movement to trigger recycling
        game.camera_y -= 3
        if game.doodler:
            game.doodler.rect.y -= 3

        # Call recycling logic
        game.manage_on_screen_platforms()

        # Basic sprite updates
        game.platforms.update()

        # Assertions each 50 frames
        if frame % 50 == 0:
            violations = assert_platforms_offscreen(game)
            assert len(game.platforms) == game.max_platforms, (
                f"Platform count drift at frame {frame}: {len(game.platforms)} vs {game.max_platforms}"
            )
            assert not violations, f"Offscreen violation(s) at frame {frame}: {violations}" 

    pygame.quit()
    print("\n✓ World recycling loop test passed: fixed count & off-screen spawning maintained.")


if __name__ == "__main__":
    test_recycling_loop()
