#!/usr/bin/env python3

"""
Test Hard Mode conservative positioning in all platform generation functions
"""

import sys
import os
import pygame
import random
import math

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def test_hard_mode_conservative_positioning():
    """Test that all platform generation functions use conservative positioning in Hard Mode"""
    print("Testing Hard Mode conservative positioning...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    
    # Initialize game to set up platform pool and doodler
    game.init_game_objects()
    
    print(f"Hard Mode max platforms: {game.max_platforms}")
    print(f"Doodler starting position: {game.doodler.rect.center}")
    
    # Test 1: Test generate_platforms_below with Hard Mode
    print("\n=== Testing generate_platforms_below ===")
    original_platforms = len(game.platforms)
    game.generate_platforms_below()
    
    new_platforms = []
    for platform in game.platforms:
        # Find platforms that weren't there before (approximate)
        if len(new_platforms) < (len(game.platforms) - original_platforms):
            new_platforms.append(platform)
    
    for i, platform in enumerate(new_platforms[-2:]):  # Check last 2 platforms
        print(f"Platform {i+1} position: {platform.rect.center}")
    
    # Test 2: Test generate_platforms_around_doodler with Hard Mode
    print("\n=== Testing generate_platforms_around_doodler ===")
    game.platforms.empty()  # Clear platforms
    game.recent_platform_positions = []
    doodler_x = game.doodler.rect.centerx
    
    game.generate_platforms_around_doodler()
    
    unreachable_count = 0
    for platform in game.platforms:
        horizontal_distance = abs(platform.rect.centerx - doodler_x)
        print(f"Platform at {platform.rect.center}, horizontal distance from doodler: {horizontal_distance}px")
        
        # Check if platform is within conservative Hard Mode reach (±60px)
        if horizontal_distance > 60:
            unreachable_count += 1
            print(f"  WARNING: Platform may be too far horizontally (>{60}px)")
    
    print(f"Platforms outside conservative range: {unreachable_count}/{len(game.platforms)}")
    
    # Test 3: Test generate_single_platform_above with Hard Mode
    print("\n=== Testing generate_single_platform_above ===")
    game.platforms.empty()
    game.recent_platform_positions = [(doodler_x, game.doodler.rect.y)]
    
    target_y = game.doodler.rect.y - 200
    game.generate_single_platform_above(target_y)
    
    if len(game.platforms) > 0:
        platform = list(game.platforms)[0]
        horizontal_distance = abs(platform.rect.centerx - doodler_x)
        print(f"Generated platform at {platform.rect.center}, horizontal distance: {horizontal_distance}px")
        
        if horizontal_distance > 60:
            print(f"  WARNING: Single platform too far horizontally (>{60}px)")
        else:
            print(f"  ✓ Single platform within conservative range")
    
    # Test 4: Test ensure_reachable_platform with Hard Mode
    print("\n=== Testing ensure_reachable_platform ===")
    game.platforms.empty()
    
    game.ensure_reachable_platform(doodler_x, game.doodler.rect.y)
    
    if len(game.platforms) > 0:
        platform = list(game.platforms)[0]
        horizontal_distance = abs(platform.rect.centerx - doodler_x)
        print(f"Emergency platform at {platform.rect.center}, horizontal distance: {horizontal_distance}px")
        
        if horizontal_distance > 60:
            print(f"  WARNING: Emergency platform too far horizontally (>{60}px)")
        else:
            print(f"  ✓ Emergency platform within conservative range")
    
    print("\n=== Hard Mode Conservative Positioning Test Complete ===")
    
    pygame.quit()

if __name__ == "__main__":
    test_hard_mode_conservative_positioning()