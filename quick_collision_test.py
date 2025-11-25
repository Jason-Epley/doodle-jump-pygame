#!/usr/bin/env python3
"""
Quick test script to verify collision detection fixes work correctly.
"""

import pygame
import sys
import os

# Add the current directory to path so we can import the game
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def test_collision_fixes():
    """Test that collision fixes prevent infinite loops."""
    print("Testing collision detection fixes...")
    
    pygame.init()
    game = Game()
    
    # Quick test - run for a few seconds
    import time
    start_time = time.time()
    test_duration = 5  # 5 seconds
    
    try:
        while time.time() - start_time < test_duration:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                    
            game.handle_events()
            if hasattr(game, 'update_game'):
                game.update_game()
            else:
                # Manually update key components
                game.doodler.update()
                game.handle_collisions()
            
            # Check if doodler is stuck (velocity near zero for too long)
            if abs(game.doodler.vel_y) < 0.1:
                print(f"Warning: Doodler velocity very low: {game.doodler.vel_y}")
            
        print(f"✅ Test completed successfully! Game ran for {test_duration} seconds without freezing.")
        print(f"Final doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"Final doodler velocity: {game.doodler.vel_y}")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_collision_fixes()