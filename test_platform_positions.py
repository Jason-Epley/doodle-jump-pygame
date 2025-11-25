"""Test to see the actual positions of initial platforms"""
import pygame
import sys

pygame.init()

from doodle_jump import Game, GameMode

def test_platform_positions():
    game = Game()
    game.start_game()
    
    print("=" * 80)
    print("PLATFORM POSITION TEST")
    print("=" * 80)
    print(f"Game Mode: {game.game_mode}")
    print(f"Doodler position: X={game.doodler.rect.x}, Y={game.doodler.rect.y}")
    print(f"Doodler center: X={game.doodler.rect.centerx}, Y={game.doodler.rect.centery}")
    print(f"Total platforms: {len(game.platforms)}\n")
    
    # Sort platforms by Y position (top to bottom)
    platforms = sorted(game.platforms, key=lambda p: p.rect.y)
    
    for i, platform in enumerate(platforms):
        is_starting = getattr(platform, 'is_starting_platform', False)
        platform_center_x = platform.rect.centerx
        platform_type = platform.type.name if hasattr(platform, 'type') else "UNKNOWN"
        
        # Calculate horizontal distance from doodler
        h_dist_from_doodler = abs(platform_center_x - game.doodler.rect.centerx)
        
        # Calculate horizontal distance from previous platform (if not first)
        if i > 0:
            prev_platform = platforms[i - 1]
            h_dist_from_prev = abs(platform_center_x - prev_platform.rect.centerx)
            v_dist_from_prev = platform.rect.y - prev_platform.rect.y
        else:
            h_dist_from_prev = 0
            v_dist_from_prev = 0
        
        marker = "[STARTING]" if is_starting else ""
        print(f"Platform {i} {marker}:")
        print(f"  Position: X={platform.rect.x}, Y={platform.rect.y}")
        print(f"  Center: X={platform_center_x}")
        print(f"  Type: {platform_type}")
        print(f"  H-Dist from Doodler: {h_dist_from_doodler}px")
        if i > 0:
            print(f"  H-Dist from prev platform: {h_dist_from_prev}px")
            print(f"  V-Dist from prev platform: {v_dist_from_prev}px")
        print()
    
    # Check reachability
    print("=" * 80)
    print("REACHABILITY ANALYSIS")
    print("=" * 80)
    
    reach_limit = 120  # Normal mode limit
    unreachable = []
    
    for i in range(1, len(platforms)):
        platform = platforms[i]
        prev_platform = platforms[i - 1]
        platform_center_x = platform.rect.centerx
        prev_center_x = prev_platform.rect.centerx
        h_dist = abs(platform_center_x - prev_center_x)
        
        if h_dist > reach_limit:
            unreachable.append((i, h_dist))
            print(f"UNREACHABLE: Platform {i} is {h_dist}px away from Platform {i-1}")
    
    if not unreachable:
        print("All platforms are reachable!")
    
    pygame.quit()

if __name__ == "__main__":
    test_platform_positions()
