#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def final_validation_test():
    """Final comprehensive test to validate all fixes"""
    print("🎮 FINAL VALIDATION TEST")
    print("=" * 60)
    
    # Initialize pygame
    pygame.init()
    
    issues_found = []
    
    try:
        # Test 1: Game initialization
        print("1. Testing game initialization...")
        game = Game()
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        if game.doodler is None:
            issues_found.append("Doodler not initialized")
        if len(game.platforms) == 0:
            issues_found.append("No platforms generated")
        else:
            print(f"   ✓ Game initialized with {len(game.platforms)} platforms")
        
        # Test 2: Platform visibility
        print("2. Testing platform visibility...")
        starting_platforms = 0
        for platform in game.platforms:
            screen_y = platform.rect.y - game.camera_y
            if screen_y >= 400:  # Bottom area where doodler starts
                starting_platforms += 1
        
        if starting_platforms == 0:
            issues_found.append("No platforms in starting area")
        else:
            print(f"   ✓ {starting_platforms} platforms in starting area")
        
        # Test 3: Camera coordinate system
        print("3. Testing camera coordinate transformations...")
        game.update_visible_platforms()
        visible_count = len(game.visible_platforms)
        
        if visible_count == 0:
            issues_found.append("No visible platforms after update")
        else:
            print(f"   ✓ {visible_count} platforms visible")
        
        # Test 4: Platform persistence during updates
        print("4. Testing platform persistence...")
        initial_count = len(game.platforms)
        
        for _ in range(5):
            if game.doodler:
                game.doodler.update()
            game.update_camera()
            game.update_visible_platforms()
        
        final_count = len(game.platforms)
        if final_count < initial_count - 2:  # Allow some removal but not mass deletion
            issues_found.append(f"Too many platforms removed ({initial_count} -> {final_count})")
        else:
            print(f"   ✓ Platform count stable ({initial_count} -> {final_count})")
        
        # Test 5: Coordinate consistency
        print("5. Testing coordinate consistency...")
        coordinate_issues = 0
        for platform in game.visible_platforms:
            screen_y = platform.rect.y - game.camera_y
            if screen_y < -200 or screen_y > SCREEN_HEIGHT + 200:
                coordinate_issues += 1
        
        if coordinate_issues > 0:
            issues_found.append(f"{coordinate_issues} platforms with incorrect screen coordinates")
        else:
            print("   ✓ All visible platforms have correct screen coordinates")
            
    except Exception as e:
        issues_found.append(f"Exception during testing: {str(e)}")
    
    finally:
        pygame.quit()
    
    print("\n" + "=" * 60)
    if len(issues_found) == 0:
        print("🎉 ALL TESTS PASSED!")
        print("✓ Platform visibility issue has been RESOLVED")
        print("✓ Game should now work correctly")
        print("✓ Platforms will be visible at game start")
        print("✓ Camera coordinate system is consistent")
        print("✓ Platform management is stable")
    else:
        print("❌ Issues found:")
        for issue in issues_found:
            print(f"   • {issue}")
    
    print("=" * 60)
    return len(issues_found) == 0

if __name__ == "__main__":
    success = final_validation_test()
    
    if success:
        print("\n🚀 The game is ready to play!")
        print("   Start Normal Mode and platforms should be visible immediately.")
    else:
        print("\n⚠️  Some issues remain - check the output above.")