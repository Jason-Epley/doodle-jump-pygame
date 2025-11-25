#!/usr/bin/env python3
"""Debug script to verify platform reachability at game start"""
import pygame
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

pygame.init()

# Test all three modes
for mode in [GameMode.NORMAL, GameMode.HARD, GameMode.TYPING]:
    print(f"\n{'='*60}")
    print(f"Testing {mode.value.upper()} Mode")
    print(f"{'='*60}")
    
    game = Game()
    game.game_mode = mode
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    
    # Sort platforms by Y position (bottom to top)
    platforms_sorted = sorted(game.platforms, key=lambda p: p.rect.y, reverse=True)
    
    # Find starting platform
    starting_platform = None
    for p in platforms_sorted:
        if getattr(p, 'is_starting_platform', False):
            starting_platform = p
            break
    
    if not starting_platform:
        print("❌ ERROR: No starting platform found!")
        continue
    
    start_center_x = starting_platform.rect.x + 80
    start_y = starting_platform.rect.y
    
    print(f"\nStarting Platform:")
    print(f"  Position: X={starting_platform.rect.x}, Y={start_y}")
    print(f"  Center X: {start_center_x}")
    print(f"\nDoodler:")
    print(f"  Position: X={game.doodler.rect.x}, Y={game.doodler.rect.y}")
    print(f"  Center X: {game.doodler.rect.centerx}")
    
    # Mode-specific reach limits
    if mode == GameMode.HARD:
        h_limit = 80
    elif mode == GameMode.NORMAL:
        h_limit = 120
    else:
        h_limit = 140
    
    print(f"\nReachability Limits: Horizontal={h_limit}px, Vertical=140px")
    print(f"\nPlatforms above starting platform:")
    
    issue_found = False
    prev_center = start_center_x
    platform_num = 0
    
    for i, platform in enumerate(platforms_sorted):
        if getattr(platform, 'is_starting_platform', False):
            continue
        
        platform_num += 1
        center_x = platform.rect.x + 80
        h_dist_from_start = abs(center_x - start_center_x)
        h_dist_from_prev = abs(center_x - prev_center)
        v_dist_from_start = start_y - platform.rect.y
        
        status = "✅"
        if h_dist_from_prev > h_limit:
            status = "❌ UNREACHABLE"
            issue_found = True
        elif h_dist_from_prev > h_limit * 0.8:
            status = "⚠️  NEAR LIMIT"
        
        print(f"\n  Platform {platform_num}: {status}")
        print(f"    Position: X={platform.rect.x}, Y={platform.rect.y}")
        print(f"    Center X: {center_x}")
        print(f"    H-dist from start: {h_dist_from_start}px")
        print(f"    H-dist from prev: {h_dist_from_prev}px (limit: {h_limit}px)")
        print(f"    V-dist from start: {v_dist_from_start}px")
        
        if platform_num <= 3:  # Only check first few platforms
            prev_center = center_x
    
    if issue_found:
        print(f"\n{'='*60}")
        print("❌ REACHABILITY ISSUES DETECTED!")
        print(f"{'='*60}")
    else:
        print(f"\n{'='*60}")
        print("✅ All platforms are reachable")
        print(f"{'='*60}")

pygame.quit()
print("\n\nTest complete.")
