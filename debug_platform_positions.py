#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def debug_platform_positions():
    """Debug platform positions during game initialization"""
    print("Debugging platform positions...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.start_game()  # Initialize the game properly
    
    print(f"Initial setup:")
    print(f"  Screen dimensions: {SCREEN_WIDTH} x {SCREEN_HEIGHT}")
    print(f"  Camera Y: {game.camera_y}")
    print(f"  Target Camera Y: {game.target_camera_y}")
    if game.doodler:
        print(f"  Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    else:
        print("  Doodler: None")
    
    # Check all platforms
    print(f"\nAll platforms ({len(game.platforms)}):")
    for i, platform in enumerate(game.platforms):
        screen_y = platform.rect.y - game.camera_y
        print(f"  Platform {i+1}: world_y={platform.rect.y}, screen_y={screen_y}, x={platform.rect.x}")
        
    # Check visible platforms calculation
    print(f"\nVisible area calculation:")
    visible_top = game.camera_y - 100
    visible_bottom = game.camera_y + SCREEN_HEIGHT + 100
    print(f"  Visible range: {visible_top} to {visible_bottom} (world coordinates)")
    
    # Manual visibility check
    visible_count = 0
    starting_area_count = 0
    for platform in game.platforms:
        if visible_top <= platform.rect.y <= visible_bottom:
            visible_count += 1
        # Check if platform is in starting area (bottom portion of screen)
        screen_y = platform.rect.y - game.camera_y
        if screen_y >= SCREEN_HEIGHT - 200:  # Bottom 200 pixels
            starting_area_count += 1
            print(f"  Starting area platform: world_y={platform.rect.y}, screen_y={screen_y}")
    
    print(f"\nVisibility results:")
    print(f"  Platforms in visible range: {visible_count}")
    print(f"  Platforms in starting area: {starting_area_count}")
    
    # Update visible platforms and check
    game.update_visible_platforms()
    print(f"  Actual visible platforms after update: {len(game.visible_platforms)}")
    
    pygame.quit()
    
    return starting_area_count > 0

if __name__ == "__main__":
    success = debug_platform_positions()
    
    if success:
        print("\n" + "="*50)
        print("PLATFORM POSITIONING: OK")
        print("✓ Platforms found in starting area")
        print("="*50)
    else:
        print("\n" + "="*50)
        print("PLATFORM POSITIONING: ISSUE FOUND")
        print("❌ No platforms in starting area!")
        print("="*50)