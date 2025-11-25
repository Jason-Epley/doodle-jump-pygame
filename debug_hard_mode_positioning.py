#!/usr/bin/env python3

"""
Debug Hard Mode platform generation to find source of wide positioning
"""

import sys
import os
import pygame

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def debug_hard_mode_positioning():
    """Debug Hard Mode platform generation to find wide positioning source"""
    print("Debugging Hard Mode platform positioning...")
    
    pygame.init()
    
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    
    print("=== Step 1: Initialize game ===")
    game.init_game_objects()
    
    print(f"After init_game_objects:")
    print(f"  Platforms: {len(game.platforms)}")
    for i, platform in enumerate(game.platforms):
        print(f"    Platform {i+1}: {platform.rect.center}")
    
    print("\n=== Step 2: Start game (calls generate_initial_platforms) ===")
    # Clear platforms to see what start_game adds
    game.platforms.empty()
    game.all_sprites.empty()
    
    # Call generate_initial_platforms directly to monitor what it creates
    print("Calling generate_initial_platforms...")
    game.generate_initial_platforms()
    
    print(f"After generate_initial_platforms:")
    print(f"  Platforms: {len(game.platforms)}")
    doodler_x = 400  # Default doodler X position
    for i, platform in enumerate(game.platforms):
        distance = abs(platform.rect.centerx - doodler_x)
        print(f"    Platform {i+1}: {platform.rect.center}, distance: {distance}px")
    
    print("\n=== Step 3: Generate platforms above ===")
    print("Calling generate_platforms_above...")
    initial_count = len(game.platforms)
    game.generate_platforms_above()
    
    new_platforms = list(game.platforms)[initial_count:]
    print(f"New platforms from generate_platforms_above: {len(new_platforms)}")
    for i, platform in enumerate(new_platforms):
        distance = abs(platform.rect.centerx - doodler_x)
        print(f"    New Platform {i+1}: {platform.rect.center}, distance: {distance}px")
    
    print("\n=== Debug Complete ===")
    
    pygame.quit()

if __name__ == "__main__":
    debug_hard_mode_positioning()