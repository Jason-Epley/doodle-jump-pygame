#!/usr/bin/env python3
"""
Test actual hard mode gameplay to identify unreachable platforms
"""

import pygame
import os
import sys
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameState, GameMode

def simulate_hard_mode_gameplay():
    """Simulate actual hard mode gameplay to test platform reachability"""
    print("Simulating Hard Mode Gameplay...")
    print("=" * 50)
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.HARD
    game.game_state = GameState.PLAYING
    game.start_game()
    
    print(f"Initial platforms: {len(game.platforms)}")
    
    # Get initial platform positions
    initial_platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
    initial_platforms.sort(key=lambda p: p[1])
    
    print("Initial platforms:")
    for i, (x, y) in enumerate(initial_platforms):
        print(f"  Platform {i}: ({x:.0f}, {y:.0f})")
    
    # Check initial reachability
    max_safe_horizontal = 100
    max_safe_vertical = 120
    
    print("\nInitial platform reachability:")
    all_reachable = True
    for i in range(len(initial_platforms) - 1):
        current = initial_platforms[i]
        next_platform = initial_platforms[i + 1]
        
        h_gap = abs(next_platform[0] - current[0])
        v_gap = abs(current[1] - next_platform[1])
        
        reachable = h_gap <= max_safe_horizontal and v_gap <= max_safe_vertical
        status = "✅" if reachable else "❌"
        print(f"  {status} Platform {i}→{i+1}: H={h_gap:.0f}px, V={v_gap:.0f}px")
        
        if not reachable:
            all_reachable = False
    
    # Test just the generate_platforms_above method
    print(f"\nTesting generate_platforms_above() method:")
    
    before_count = len(game.platforms)
    game.generate_platforms_above()
    after_count = len(game.platforms)
    
    if after_count > before_count:
        print(f"Generated {after_count - before_count} new platforms")
        
        # Get all platforms and check spacing
        all_platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        all_platforms.sort(key=lambda p: p[1])
        
        print("All platforms after generation:")
        for i, (x, y) in enumerate(all_platforms):
            print(f"  Platform {i}: ({x:.0f}, {y:.0f})")
        
        # Check all gaps
        print("\nGap analysis:")
        unreachable_found = False
        for i in range(len(all_platforms) - 1):
            current = all_platforms[i]
            next_platform = all_platforms[i + 1]
            
            h_gap = abs(next_platform[0] - current[0])
            v_gap = abs(current[1] - next_platform[1])
            
            reachable = h_gap <= max_safe_horizontal and v_gap <= max_safe_vertical
            status = "✅" if reachable else "❌"
            print(f"  {status} Platform {i}→{i+1}: H={h_gap:.0f}px, V={v_gap:.0f}px")
            
            if not reachable:
                unreachable_found = True
        
        if unreachable_found:
            print("❌ Unreachable gaps found!")
            all_reachable = False
        else:
            print("✅ All gaps are reachable!")
    
    pygame.quit()
    return all_reachable

if __name__ == "__main__":
    gameplay_ok = simulate_hard_mode_gameplay()
    
    if not gameplay_ok:
        print(f"\n🚨 Hard mode has unreachable platforms!")
    else:
        print(f"\n✅ Hard mode works correctly")