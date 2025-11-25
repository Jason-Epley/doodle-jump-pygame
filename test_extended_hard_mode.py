"""
Extended Hard Mode test - 10 seconds to ensure sustained gameplay
"""

import pygame
import sys
import time

# Initialize pygame
pygame.init()

# Import game
from doodle_jump import Game, GameState, GameMode

def test_extended_hard_mode():
    """Test that Hard Mode works correctly for extended gameplay"""
    print("Extended Hard Mode Test (10 seconds)...")
    print("=" * 60)
    
    # Create game instance
    game = Game()
    
    # Start Hard Mode
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    game.game_state = GameState.PLAYING
    game.game_start_time = time.time()
    
    print(f"Max platforms: {game.max_platforms}")
    print()
    
    # Test for 10 seconds
    test_duration = 10.0
    frame_count = 0
    start_time = time.time()
    
    max_score = 0
    
    while time.time() - start_time < test_duration:
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        
        # Update game
        game.doodler.update()
        game.platforms.update()
        game.update_camera()
        
        # Optimize platforms
        if frame_count % 10 == 0:
            game.optimize_platforms()
        
        # Track every second
        elapsed = time.time() - start_time
        if frame_count % 60 == 0:  # Every 1s at 60 FPS
            grace_status = "GRACE" if elapsed < 3.0 else "NORMAL"
            print(f"t={elapsed:.1f}s ({grace_status}): {len(game.platforms)} platforms, score={game.score}")
            max_score = max(max_score, game.score)
        
        # Check if doodler died
        if game.game_over:
            print(f"\n⚠️ DOODLER DIED at t={elapsed:.2f}s")
            print(f"Final score: {game.score}")
            pygame.quit()
            return
        
        frame_count += 1
        game.clock.tick(60)
    
    print()
    print("=" * 60)
    print(f"✓ Test PASSED - Doodler survived 10 seconds!")
    print(f"Final platform count: {len(game.platforms)}")
    print(f"Maximum score reached: {max_score}")
    
    pygame.quit()

if __name__ == "__main__":
    test_extended_hard_mode()
