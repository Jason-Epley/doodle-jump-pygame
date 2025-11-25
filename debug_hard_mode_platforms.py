#!/usr/bin/env python3
"""Debug script to analyze hard mode platform generation issues"""

import pygame
import sys
import os

# Add the game directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import game classes
try:
    from doodle_jump import DoodleJump, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT
except ImportError:
    # If import fails, we'll need to examine the file structure
    print("Failed to import from doodle_jump.py")
    print("Let's examine the platform generation directly...")
    sys.exit(1)

def debug_hard_mode_platforms():
    """Test hard mode platform generation and identify issues"""
    print("=== HARD MODE PLATFORM GENERATION DEBUG ===")
    
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    # Create game instance
    game = DoodleJump()
    game.game_mode = GameMode.HARD
    game.start_game()
    
    print(f"Initial doodler position: ({game.doodler.rect.centerx}, {game.doodler.rect.centery})")
    print(f"Initial platform count: {len(game.platforms)}")
    
    # Analyze initial platforms
    platform_positions = []
    for i, platform in enumerate(game.platforms):
        platform_positions.append((platform.rect.centerx, platform.rect.centery))
        print(f"Platform {i+1}: ({platform.rect.centerx}, {platform.rect.centery})")
    
    # Calculate gaps between platforms
    platform_positions.sort(key=lambda p: p[1])  # Sort by Y position
    
    print("\n=== PLATFORM GAP ANALYSIS ===")
    for i in range(len(platform_positions) - 1):
        current = platform_positions[i]
        next_platform = platform_positions[i + 1]
        
        vertical_gap = next_platform[1] - current[1]
        horizontal_gap = abs(next_platform[0] - current[0])
        
        # Check if gap is reachable (doodler can jump ~160px vertically, move ~200px horizontally)
        reachable = vertical_gap <= 160 and horizontal_gap <= 200
        status = "REACHABLE" if reachable else "UNREACHABLE"
        
        print(f"Gap {i+1}→{i+2}: Vertical={vertical_gap}px, Horizontal={horizontal_gap}px [{status}]")
    
    # Test platform generation around doodler
    print("\n=== TESTING PLATFORM GENERATION AROUND DOODLER ===")
    original_platform_count = len(game.platforms)
    
    # Move doodler up to trigger platform generation
    game.doodler.rect.y -= 500
    game.camera_y = game.doodler.rect.y - SCREEN_HEIGHT // 2
    
    # Trigger platform generation
    game.generate_platforms_around_doodler()
    
    new_platform_count = len(game.platforms)
    print(f"Platforms before generation: {original_platform_count}")
    print(f"Platforms after generation: {new_platform_count}")
    print(f"New platforms generated: {new_platform_count - original_platform_count}")
    
    # Check for platforms above doodler
    platforms_above = []
    for platform in game.platforms:
        if platform.rect.centery < game.doodler.rect.centery:
            distance = game.doodler.rect.centery - platform.rect.centery
            horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
            platforms_above.append((distance, horizontal_distance, platform.rect.centerx, platform.rect.centery))
    
    platforms_above.sort(key=lambda p: p[0])  # Sort by vertical distance
    
    print(f"\n=== PLATFORMS ABOVE DOODLER ===")
    print(f"Doodler position: ({game.doodler.rect.centerx}, {game.doodler.rect.centery})")
    
    reachable_count = 0
    for i, (v_dist, h_dist, x, y) in enumerate(platforms_above[:10]):  # Show first 10
        reachable = v_dist <= 160 and h_dist <= 200
        if reachable:
            reachable_count += 1
        status = "REACHABLE" if reachable else "UNREACHABLE"
        print(f"Platform {i+1}: ({x}, {y}) - V_dist={v_dist}px, H_dist={h_dist}px [{status}]")
    
    print(f"\nReachable platforms above doodler: {reachable_count}")
    
    if reachable_count == 0:
        print("\n!!! CRITICAL: NO REACHABLE PLATFORMS ABOVE DOODLER !!!")
        print("This explains why the player gets stuck in Hard Mode.")
        
        # Check generation parameters
        print(f"\nHard mode spacing parameters:")
        print(f"- Platform generation should use tight spacing for hard mode")
        print(f"- Need to ensure continuous upward path")
        
    pygame.quit()

if __name__ == "__main__":
    debug_hard_mode_platforms()