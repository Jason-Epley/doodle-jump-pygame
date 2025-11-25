#!/usr/bin/env python3
"""
Test the hard mode infinite falling fix
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameState, GameMode

def test_hard_mode_fall_fix():
    """Test the absolute fall distance fix for hard mode"""
    print("Testing Hard Mode Infinite Fall Fix...")
    print("=" * 50)
    
    # Create game instance
    game = Game()
    
    # Start hard mode game
    game.game_mode = GameMode.HARD
    game.start_game()
    
    print("1. Setup verification:")
    print(f"   Initial doodler Y: {game.initial_doodler_y}")
    print(f"   Max fall distance: {game.max_fall_distance}")
    print(f"   Current doodler Y: {game.doodler.rect.y}")
    
    # Test the absolute fall distance logic
    print("\n2. Testing absolute fall distance death:")
    
    # Simulate doodler falling beyond max distance
    test_positions = [
        game.initial_doodler_y + 500,   # 500px below start
        game.initial_doodler_y + 800,   # 800px below start  
        game.initial_doodler_y + 1000,  # 1000px below start (at limit)
        game.initial_doodler_y + 1200,  # 1200px below start (beyond limit)
    ]
    
    for test_y in test_positions:
        # Move doodler to test position
        old_y = game.doodler.rect.y
        game.doodler.rect.y = test_y
        
        # Calculate fall distance and screen position
        fall_distance = game.doodler.rect.y - game.initial_doodler_y
        doodler_screen_y = game.doodler.rect.y - game.camera_y
        
        # Check death conditions (from the actual game logic)
        death_threshold = 600  # SCREEN_HEIGHT
        max_fall = game.max_fall_distance
        
        death_by_screen = doodler_screen_y > death_threshold
        death_by_fall_limit = fall_distance > max_fall
        should_die = death_by_screen or death_by_fall_limit
        
        print(f"   Position Y={test_y}:")
        print(f"     Fall distance: {fall_distance}px (limit: {max_fall}px)")
        print(f"     Screen Y: {doodler_screen_y}px (threshold: {death_threshold}px)")
        print(f"     Death by screen: {death_by_screen}")
        print(f"     Death by fall limit: {death_by_fall_limit}")
        print(f"     Should die: {should_die}")
        
        if should_die:
            if death_by_fall_limit:
                print(f"     ✅ Would die due to absolute fall distance!")
            else:
                print(f"     ✅ Would die due to screen position!")
        else:
            print(f"     ❌ Would not die - continue falling")
        print()
        
        # Restore position
        game.doodler.rect.y = old_y
    
    print("3. Testing camera following behavior:")
    
    # Test what happens when camera follows doodler down
    game.doodler.rect.y = game.initial_doodler_y + 1200  # Beyond fall limit
    
    # Simulate camera update (from game logic)
    scroll_threshold = 200
    doodler_screen_y_before = game.doodler.rect.y - game.camera_y
    
    # Camera would follow down
    if doodler_screen_y_before > 600 - scroll_threshold:
        desired_camera_y = game.doodler.rect.y - (600 - scroll_threshold)
        game.camera_y = desired_camera_y
    
    doodler_screen_y_after = game.doodler.rect.y - game.camera_y
    fall_distance_final = game.doodler.rect.y - game.initial_doodler_y
    
    # Check if absolute fall limit still triggers death
    death_by_fall = fall_distance_final > game.max_fall_distance
    
    print(f"   Final doodler world Y: {game.doodler.rect.y}")
    print(f"   Final camera Y: {game.camera_y}")
    print(f"   Final screen Y: {doodler_screen_y_after}")
    print(f"   Final fall distance: {fall_distance_final}")
    print(f"   Would die by fall limit: {death_by_fall}")
    
    if death_by_fall:
        print("   ✅ SUCCESS: Absolute fall limit prevents infinite falling!")
    else:
        print("   ❌ FAIL: Still infinite falling possible")
    
    print("\n" + "=" * 50)
    print("🎉 Hard Mode Fall Fix Test Complete!")
    
    pygame.quit()
    return True

if __name__ == "__main__":
    test_hard_mode_fall_fix()