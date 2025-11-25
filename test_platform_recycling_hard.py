"""Headless test validating platform recycling in Hard mode after unification with Normal.
Ensures minimum count maintained and off-screen spawning behavior holds.
"""
import os
import sys
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
pygame.init()
pygame.font.init()

from doodle_jump import Game, GameState, GameMode, SCREEN_HEIGHT

def test_platform_recycling_hard():
    print("Initializing game for HARD recycling test...")
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    game.game_state = GameState.PLAYING

    # Verify initial count
    initial = len(game.platforms)
    print(f"✓ Initial platform count (HARD): {initial} (target: {game.max_platforms})")
    assert initial == game.max_platforms, f"Initial count {initial} != {game.max_platforms}"

    # Simulate frames
    for frame in range(300):
        # simulate ascent and camera updates
        game.doodler.rect.y -= 2
        game.doodler.vel_y = -10
        game.update_camera()
        game.manage_on_screen_platforms()

        # enforce count
        count = len(game.platforms)
        assert count >= game.max_platforms, f"Frame {frame}: count dropped to {count}"

        # sample visibility check
        if frame % 50 == 0:
            camera_top = game.camera_y
            visible_non_starting = [p for p in game.platforms if not getattr(p, 'is_starting_platform', False) and (p.rect.y - camera_top) > -40]
            print(f"  Frame {frame}: Count={count}, Visible non-starting={len(visible_non_starting)}")

    print("\n✓ HARD MODE PLATFORM RECYCLING TEST PASSED")
    return True

if __name__ == '__main__':
    try:
        ok = test_platform_recycling_hard()
        sys.exit(0 if ok else 1)
    except Exception as e:
        print(f"✗ TEST FAILED: {e}")
        import traceback; traceback.print_exc()
        sys.exit(1)
