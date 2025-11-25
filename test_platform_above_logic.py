#!/usr/bin/env python3

"""
Test the exact logic in generate_platforms_above with debugging
"""

import sys
import os
import pygame
import random

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def test_platform_above_logic():
    """Test the exact platform above generation logic"""
    print("Testing generate_platforms_above logic...")
    
    pygame.init()
    
    game = Game()
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    
    # Create some initial platforms to have a reference
    game.generate_initial_platforms()
    
    print(f"Starting platforms:")
    for i, platform in enumerate(game.platforms):
        print(f"  Platform {i+1}: {platform.rect.center}")
    
    # Simulate the generate_platforms_above logic
    try:
        highest_platform = min(platform.rect.y for platform in game.platforms)
        print(f"\nHighest platform Y: {highest_platform}")
    except ValueError:
        print("No platforms found")
        return
    
    # Find the platform at the highest position for reference X
    highest_platform_obj = None
    for platform in game.platforms:
        if platform.rect.y == highest_platform:
            highest_platform_obj = platform
            break
    
    last_x = highest_platform_obj.rect.centerx if highest_platform_obj else SCREEN_WIDTH // 2
    print(f"Starting last_x: {last_x}")
    
    # Simulate platform generation
    platform_count = 2  # Hard Mode generates 2 platforms
    for i in range(platform_count):
        print(f"\n--- Generating platform {i+1} ---")
        
        # Vertical spacing
        vertical_spacing = random.randint(70, 90)
        y = highest_platform - 50 - (i * vertical_spacing)
        print(f"  Y position: {y} (spacing: {vertical_spacing})")
        
        # Hard Mode horizontal positioning
        max_safe_distance = 40
        x = last_x + random.randint(-max_safe_distance, max_safe_distance)
        x = max(50, min(SCREEN_WIDTH - 130, x))
        
        print(f"  X calculation: last_x={last_x} + random(±{max_safe_distance}) = {x}")
        print(f"  Distance from doodler (400): {abs(x - 400)}px")
        
        last_x = x
    
    pygame.quit()

if __name__ == "__main__":
    test_platform_above_logic()