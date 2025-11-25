#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def debug_visible_platforms_issue():
    """Debug the visible platforms calculation issue"""
    print("Debugging visible platforms calculation...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance and start
    game = Game()
    game.game_mode = GameMode.NORMAL
    game.start_game()
    
    print(f"Initial state:")
    print(f"  Camera Y: {game.camera_y}")
    print(f"  Total platforms: {len(game.platforms)}")
    
    # Show all platforms and their positions
    print(f"\nAll platforms:")
    for i, platform in enumerate(game.platforms):
        screen_y = platform.rect.y - game.camera_y
        print(f"  {i+1}: world_y={platform.rect.y}, screen_y={screen_y}")
    
    # Manual visibility calculation
    print(f"\nManual visibility calculation:")
    visible_top = game.camera_y - 100  # -100
    visible_bottom = game.camera_y + SCREEN_HEIGHT + 100  # 700
    print(f"  Visible range: {visible_top} to {visible_bottom}")
    
    manual_visible = []
    for platform in game.platforms:
        if visible_top <= platform.rect.y <= visible_bottom:
            manual_visible.append(platform)
    
    print(f"  Manual count: {len(manual_visible)}")
    
    # Call update_visible_platforms and see what happens
    print(f"\nCalling update_visible_platforms()...")
    game.update_visible_platforms()
    print(f"  After update: {len(game.visible_platforms)}")
    
    # Check what's in visible_platforms
    print(f"\nPlatforms in visible_platforms sprite group:")
    for i, platform in enumerate(game.visible_platforms):
        screen_y = platform.rect.y - game.camera_y
        print(f"  {i+1}: world_y={platform.rect.y}, screen_y={screen_y}")
    
    # Test if the sprite group is working correctly
    print(f"\nTesting sprite group operations:")
    print(f"  visible_platforms type: {type(game.visible_platforms)}")
    print(f"  platforms type: {type(game.platforms)}")
    
    # Try manual sprite group operation
    test_group = pygame.sprite.Group()
    for platform in game.platforms:
        if visible_top <= platform.rect.y <= visible_bottom:
            test_group.add(platform)
    print(f"  Manual sprite group count: {len(test_group)}")
    
    pygame.quit()

if __name__ == "__main__":
    debug_visible_platforms_issue()