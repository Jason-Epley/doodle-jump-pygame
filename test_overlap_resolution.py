#!/usr/bin/env python3

"""
Test if the overlap resolution system is moving platforms too far
"""

import sys
import os
import pygame

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Monkey patch the find_non_overlapping_position to add debug output
original_find_non_overlapping_position = None

def debug_find_non_overlapping_position(self, initial_x, initial_y, max_attempts=20, width=80, height=15):
    """Debug version that shows position changes"""
    result_x, result_y = original_find_non_overlapping_position(self, initial_x, initial_y, max_attempts, width, height)
    
    if abs(result_x - initial_x) > 5 or abs(result_y - initial_y) > 5:
        print(f"    OVERLAP RESOLUTION: ({initial_x}, {initial_y}) -> ({result_x}, {result_y})")
        print(f"      Distance change: {abs(result_x - initial_x)}px horizontally")
    
    return result_x, result_y

def test_overlap_resolution():
    """Test if overlap resolution is causing positioning issues"""
    print("Testing overlap resolution impact on Hard Mode positioning...")
    
    pygame.init()
    
    from doodle_jump import Game, GameMode
    
    # Monkey patch the function
    global original_find_non_overlapping_position
    original_find_non_overlapping_position = Game.find_non_overlapping_position
    Game.find_non_overlapping_position = debug_find_non_overlapping_position
    
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    
    print(f"Doodler position: {game.doodler.rect.center}")
    
    # Clear platforms and generate fresh ones
    game.platforms.empty()
    game.all_sprites.empty()
    
    print(f"\n=== Testing with overlap resolution monitoring ===")
    game.generate_initial_platforms()
    
    for i, platform in enumerate(game.platforms):
        dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
        print(f"Initial Platform {i+1}: {platform.rect.center}, distance: {dist}px")
    
    initial_count = len(game.platforms)
    game.generate_platforms_above()
    
    new_platforms = list(game.platforms)[initial_count:]
    for i, platform in enumerate(new_platforms):
        dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
        print(f"New Platform {i+1}: {platform.rect.center}, distance: {dist}px")
    
    pygame.quit()

if __name__ == "__main__":
    test_overlap_resolution()