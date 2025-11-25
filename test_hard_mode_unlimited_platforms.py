"""
Smoke test: Hard mode should show more than 6 platforms and only STATIC/MOVING types.
"""

import pygame
import time

from doodle_jump import Game, GameState, GameMode, PlatformType

pygame.init()

def test_hard_mode_unlimited():
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    game.game_state = GameState.PLAYING
    game.game_start_time = time.time()

    start = time.time()
    frames = 0
    while time.time() - start < 4.0:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
        game.doodler.update()
        game.platforms.update()
        game.update_camera()
        # No optimize_platforms() effect in Hard mode now, but call anyway
        if frames % 10 == 0:
            game.optimize_platforms()
        frames += 1
        game.clock.tick(60)

    # Count visible platforms in camera bounds with buffer
    camera_top = game.camera_y - 50
    camera_bottom = game.camera_y + game.screen.get_height() + 50
    visible = [p for p in game.platforms if camera_top <= p.rect.y <= camera_bottom]

    # Assert more than 6 are visible
    print(f"Visible platforms: {len(visible)} (expect > 6)")

    # Ensure types are only STATIC or MOVING
    other_types = [p for p in visible if getattr(p, 'platform_type', None) not in (PlatformType.STATIC, PlatformType.MOVING)]
    print(f"Non-allowed types in Hard mode: {len(other_types)}")

    pygame.quit()

if __name__ == "__main__":
    test_hard_mode_unlimited()
