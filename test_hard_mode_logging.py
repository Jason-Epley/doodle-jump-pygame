"""Quick test to capture Hard mode platform removal logs"""
import pygame
import sys
import time

# Add parent directory to path to import the game
sys.path.insert(0, '.')

from doodle_jump import Game, GameState, GameMode

def test_hard_mode_logging():
    """Run Hard mode for 5 seconds to capture removal logs"""
    pygame.init()
    game = Game()
    
    # Start Hard mode directly
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.start_game()
    
    print("\n" + "="*60)
    print("HARD MODE LOGGING TEST - Monitoring for 5 seconds")
    print("="*60)
    print(f"Max platforms: {game.max_platforms}")
    print(f"Initial platform count: {len(game.platforms)}")
    print(f"Game start time: {game.game_start_time}")
    print("="*60 + "\n")
    
    # Run for 5 seconds
    test_start = time.time()
    frame_count = 0
    
    while time.time() - test_start < 5.0:
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        
        # Update game
        if game.game_state == GameState.PLAYING and not game.paused:
            game.all_sprites.update()
            
            if game.bounce_cooldown > 0:
                game.bounce_cooldown -= 1
                if game.bounce_cooldown == 0:
                    game.last_bounce_platform = None
            
            game.update_sprite_tracking()
            game.check_music_playback()
            
            # Platform optimization (this is where logging happens)
            platform_stats = game.optimize_platforms()
            
            sprite_stats = game.aggressive_sprite_cleanup()
            
            if sprite_stats.get('cleanup_triggered', False) or platform_stats.get('cleanup_triggered', False):
                game.update_spatial_grid()
            
            game.update_spatial_structures()
            game.handle_collisions()
            game.handle_typing_challenge()
            game.update_camera()
            game.check_game_over()
        
        # Render (minimal - just to keep game running)
        game.screen.fill((173, 216, 230))
        game.draw_culled_sprites()
        pygame.display.flip()
        game.clock.tick(60)
        
        frame_count += 1
        
        # Log platform count every 30 frames (0.5 seconds)
        if frame_count % 30 == 0:
            elapsed = time.time() - test_start
            print(f"t={elapsed:.2f}s: {len(game.platforms)} platforms on screen")
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print(f"Final platform count: {len(game.platforms)}")
    print(f"Total frames: {frame_count}")
    print("="*60 + "\n")
    
    pygame.quit()

if __name__ == "__main__":
    test_hard_mode_logging()
