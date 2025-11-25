#!/usr/bin/env python3

"""
Targeted test to verify Hard Mode conservative positioning works correctly
"""

import sys
import os
import pygame

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def test_hard_mode_conservative_only():
    """Test only the conservative positioning aspects of Hard Mode"""
    print("Testing Hard Mode Conservative Positioning...")
    
    pygame.init()
    
    for test_run in range(3):
        print(f"\n=== Test Run {test_run + 1} ===")
        
        game = Game()
        game.game_mode = GameMode.HARD
        game.set_platform_limits_for_mode()
        game.init_game_objects()
        
        doodler_x = game.doodler.rect.centerx
        print(f"Doodler position: ({doodler_x}, {game.doodler.rect.y})")
        
        # Test initial platforms
        initial_platforms = list(game.platforms)
        print(f"Initial platforms: {len(initial_platforms)}")
        for i, platform in enumerate(initial_platforms):
            distance = abs(platform.rect.centerx - doodler_x)
            print(f"  Platform {i+1}: {platform.rect.center}, distance: {distance}px {'✅' if distance <= 80 else '⚠️'}")
        
        # Clear and generate fresh platforms
        game.platforms.empty()
        game.recent_platform_positions = [(doodler_x, game.doodler.rect.y)]
        
        # Test generate_platforms_above (should use conservative positioning)
        print("\nTesting generate_platforms_above:")
        game.generate_platforms_above()
        
        new_platforms = list(game.platforms)
        for i, platform in enumerate(new_platforms):
            distance = abs(platform.rect.centerx - doodler_x)
            print(f"  New Platform {i+1}: {platform.rect.center}, distance: {distance}px {'✅' if distance <= 80 else '⚠️'}")
        
        # Test generate_platforms_below
        print("\nTesting generate_platforms_below:")
        initial_count = len(game.platforms)
        game.generate_platforms_below()
        
        below_platforms = list(game.platforms)[initial_count:]
        for i, platform in enumerate(below_platforms):
            distance = abs(platform.rect.centerx - doodler_x)
            print(f"  Below Platform {i+1}: {platform.rect.center}, distance: {distance}px {'✅' if distance <= 80 else '⚠️'}")
    
    print("\n✅ Hard Mode Conservative Positioning Test Complete")
    pygame.quit()

if __name__ == "__main__":
    test_hard_mode_conservative_only()