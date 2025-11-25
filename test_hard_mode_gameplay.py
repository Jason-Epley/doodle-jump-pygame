#!/usr/bin/env python3

"""
Quick Hard Mode gameplay test to verify reachability improvements
"""

import sys
import os
import pygame

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def test_hard_mode_gameplay():
    """Test actual Hard Mode gameplay for reachability"""
    print("Testing Hard Mode gameplay reachability...")
    
    pygame.init()
    
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.start_game()
    
    print(f"Hard Mode initialized:")
    print(f"  Max platforms: {game.max_platforms}")
    print(f"  Initial platforms: {len(game.platforms)}")
    print(f"  Doodler position: {game.doodler.rect.center}")
    
    # Check platform reachability
    unreachable_count = 0
    doodler_x = game.doodler.rect.centerx
    
    for i, platform in enumerate(game.platforms):
        horizontal_distance = abs(platform.rect.centerx - doodler_x)
        print(f"  Platform {i+1}: {platform.rect.center}, distance: {horizontal_distance}px")
        
        # Conservative Hard Mode should keep platforms within ±60px
        if horizontal_distance > 60:
            unreachable_count += 1
            print(f"    ⚠️  Platform may be unreachable (>{60}px)")
        else:
            print(f"    ✅ Platform reachable")
    
    print(f"\nHard Mode Reachability Summary:")
    print(f"  Total platforms: {len(game.platforms)}")
    print(f"  Potentially unreachable: {unreachable_count}")
    print(f"  Reachability rate: {((len(game.platforms) - unreachable_count) / len(game.platforms) * 100):.1f}%")
    
    # Test platform generation during gameplay simulation
    print(f"\n=== Simulating platform generation ===")
    game.generate_platforms_above()
    
    new_platforms = list(game.platforms)[-3:]  # Check last 3 generated platforms
    for i, platform in enumerate(new_platforms):
        horizontal_distance = abs(platform.rect.centerx - doodler_x)
        print(f"  New Platform {i+1}: {platform.rect.center}, distance: {horizontal_distance}px")
        
        if horizontal_distance > 60:
            print(f"    ⚠️  Newly generated platform may be unreachable")
        else:
            print(f"    ✅ Newly generated platform reachable")
    
    print(f"\n✅ Hard Mode gameplay test complete!")
    
    pygame.quit()

if __name__ == "__main__":
    test_hard_mode_gameplay()