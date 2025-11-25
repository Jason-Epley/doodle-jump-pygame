#!/usr/bin/env python3

"""
Debug Hard Mode platform positioning to find why some platforms are still too far
"""

import sys
import os
import pygame

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def debug_platform_generation():
    """Debug the exact platform generation process for Hard Mode"""
    print("Debugging Hard Mode platform generation process...")
    
    pygame.init()
    
    # Create game and set Hard Mode
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    
    print(f"Initial setup:")
    print(f"  Game mode: {game.game_mode}")
    print(f"  Max platforms: {game.max_platforms}")
    print(f"  Doodler position: {game.doodler.rect.center}")
    
    # Clear all platforms to start fresh
    game.platforms.empty()
    game.all_sprites.empty()
    game.recent_platform_positions = []
    
    print(f"\n=== Testing generate_initial_platforms ===")
    game.generate_initial_platforms()
    
    print(f"After generate_initial_platforms: {len(game.platforms)} platforms")
    doodler_x = game.doodler.rect.centerx
    for i, platform in enumerate(game.platforms):
        dist = abs(platform.rect.centerx - doodler_x)
        print(f"  Platform {i+1}: {platform.rect.center}, distance: {dist}px")
    
    print(f"\n=== Testing generate_platforms_above ===")
    initial_count = len(game.platforms)
    
    # Manually call the function that's causing issues
    game.generate_platforms_above()
    
    new_platforms = list(game.platforms)[initial_count:]
    print(f"New platforms from generate_platforms_above: {len(new_platforms)}")
    for i, platform in enumerate(new_platforms):
        dist = abs(platform.rect.centerx - doodler_x)
        print(f"  New Platform {i+1}: {platform.rect.center}, distance: {dist}px")
    
    pygame.quit()

if __name__ == "__main__":
    debug_platform_generation()