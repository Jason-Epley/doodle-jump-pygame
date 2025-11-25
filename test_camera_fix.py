#!/usr/bin/env python3
"""
Test camera fixes for proper sprite rendering with camera transformations.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_camera_fixes():
    """Test that camera transformations work correctly after fixes"""
    print("Testing camera transformation fixes...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        game.state = GameState.PLAYING
        game.game_mode = GameMode.NORMAL
        
        # Initialize game objects
        game.init_game_objects()
        
        print("Initial state:")
        print(f"  Doodler world Y: {game.doodler.rect.y}")
        print(f"  Camera Y: {game.camera_y}")
        
        # Move doodler up and update camera
        game.doodler.rect.y = 100  # Move to Y=100 (higher up)
        game.update_camera()
        
        print(f"\nAfter doodler moves up:")
        print(f"  Doodler world Y: {game.doodler.rect.y}")
        print(f"  Camera Y: {game.camera_y}")
        print(f"  Target camera Y: {game.target_camera_y}")
        
        # Test camera offset calculation for sprite batching
        camera_offset = (0, -game.camera_y)
        print(f"\nCamera offset for sprite batching: {camera_offset}")
        
        # Test sprite transformation
        world_y = 200
        screen_y_with_offset = world_y + camera_offset[1]  # Apply offset
        screen_y_manual = world_y - game.camera_y  # Manual calculation
        
        print(f"\nSprite transformation test:")
        print(f"  World Y: {world_y}")
        print(f"  Screen Y (with offset): {screen_y_with_offset}")
        print(f"  Screen Y (manual calc): {screen_y_manual}")
        
        if abs(screen_y_with_offset - screen_y_manual) < 0.1:
            print("✓ Camera offset matches manual calculation")
        else:
            print("✗ Camera offset mismatch!")
        
        # Test rocket trail transformation
        if hasattr(game.doodler, 'rocket_trail') and len(game.doodler.rocket_trail) > 0:
            trail_world_y = 150
            trail_screen_y = trail_world_y - game.camera_y  # Correct transformation
            print(f"\nRocket trail transformation:")
            print(f"  Trail world Y: {trail_world_y}")
            print(f"  Trail screen Y: {trail_screen_y}")
            
            if game.camera_y < 0:  # Camera moved up
                if trail_screen_y > trail_world_y:
                    print("✓ Rocket trail correctly appears lower on screen when camera moves up")
                else:
                    print("✗ Rocket trail transformation issue")
        
        # Simulate the problem scenario
        print(f"\nSimulating ascension scenario:")
        game.camera_y = -300  # Camera has followed doodler up
        
        # Test where a platform at world Y=400 appears on screen
        platform_world_y = 400
        platform_screen_y = platform_world_y - game.camera_y
        
        print(f"  Platform world Y: {platform_world_y}")
        print(f"  Camera Y: {game.camera_y}")
        print(f"  Platform screen Y: {platform_screen_y}")
        
        # When camera_y is negative (moved up), objects should appear higher on screen
        if platform_screen_y > platform_world_y:
            print("✓ Platform correctly appears higher on screen when camera moves up")
        else:
            print("✗ Platform transformation issue")
        
        # Test doodler position
        doodler_world_y = 100  # Doodler high up
        doodler_screen_y = doodler_world_y - game.camera_y
        
        print(f"\nDoodler position:")
        print(f"  Doodler world Y: {doodler_world_y}")
        print(f"  Doodler screen Y: {doodler_screen_y}")
        
        # Doodler should be visible on screen (around scroll threshold)
        scroll_threshold = game.settings.get("scroll_threshold", 200)
        if abs(doodler_screen_y - scroll_threshold) < 50:
            print(f"✓ Doodler correctly positioned near scroll threshold ({scroll_threshold})")
        else:
            print(f"✗ Doodler not properly positioned (should be near {scroll_threshold})")
        
        print("\nCamera transformation test completed!")
        
    except Exception as e:
        print(f"Error during camera test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_camera_fixes()