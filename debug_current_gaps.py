#!/usr/bin/env python3
"""
Debug current hard mode platform gaps in real gameplay
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameMode

def analyze_current_gaps():
    """Analyze the current platform gaps that are still causing issues"""
    print("Analyzing Current Hard Mode Platform Gaps...")
    print("=" * 60)
    
    # Test multiple game instances to find problematic patterns
    for test_run in range(5):
        print(f"\nTest Run {test_run + 1}:")
        
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        # Get all platforms
        platforms = [(p.rect.centerx, p.rect.y, p.rect.width) for p in game.platforms]
        platforms.sort(key=lambda p: p[1])  # Sort by Y position (lowest to highest)
        
        print(f"  Platforms generated: {len(platforms)}")
        
        # Analyze each gap
        problematic_gaps = []
        
        for i in range(len(platforms) - 1):
            current = platforms[i]
            next_platform = platforms[i + 1]
            
            # Calculate gaps
            horizontal_gap = abs(next_platform[0] - current[0])
            vertical_gap = abs(current[1] - next_platform[1])
            
            # Account for platform width in horizontal calculation
            effective_h_gap = horizontal_gap - (current[2] + next_platform[2]) / 2
            effective_h_gap = max(0, effective_h_gap)  # Can't be negative
            
            print(f"    Platform {i}→{i+1}:")
            print(f"      Positions: ({current[0]:.0f}, {current[1]:.0f}) → ({next_platform[0]:.0f}, {next_platform[1]:.0f})")
            print(f"      Raw gaps: H={horizontal_gap:.0f}px, V={vertical_gap:.0f}px")
            print(f"      Effective H gap: {effective_h_gap:.0f}px")
            
            # Define strict limits for hard mode
            max_safe_horizontal = 80   # Very conservative
            max_safe_vertical = 95     # Conservative jump height
            
            if effective_h_gap > max_safe_horizontal or vertical_gap > max_safe_vertical:
                problematic_gaps.append({
                    'run': test_run + 1,
                    'gap_id': f"{i}→{i+1}",
                    'h_gap': effective_h_gap,
                    'v_gap': vertical_gap,
                    'positions': (current, next_platform)
                })
                print(f"      ❌ PROBLEMATIC: H={effective_h_gap:.0f} (>{max_safe_horizontal}), V={vertical_gap:.0f} (>{max_safe_vertical})")
            else:
                print(f"      ✅ OK: Within safe limits")
        
        if problematic_gaps:
            print(f"  ⚠️  Found {len(problematic_gaps)} problematic gaps in this run")
        else:
            print(f"  ✅ All gaps are safe in this run")
    
    print(f"\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    
    # Now test what the actual reachable distance is
    print(f"\nTesting actual doodler reach capability:")
    
    # Doodler physics: JUMP_POWER = -16, DOODLER_SPEED = 5, GRAVITY = 0.8
    jump_power = 16
    horizontal_speed = 5
    gravity = 0.8
    
    # Time in air = 2 * jump_power / gravity
    time_in_air = (2 * jump_power) / gravity
    max_horizontal_reach = horizontal_speed * time_in_air
    
    print(f"  Time in air: {time_in_air:.1f} frames")
    print(f"  Max horizontal reach: {max_horizontal_reach:.0f}px")
    print(f"  Safe horizontal distance (70%): {max_horizontal_reach * 0.7:.0f}px")
    print(f"  Conservative distance (50%): {max_horizontal_reach * 0.5:.0f}px")
    
    # Test vertical reach
    # Max height = jump_power^2 / (2 * gravity)
    max_vertical_reach = (jump_power * jump_power) / (2 * gravity)
    print(f"  Max vertical reach: {max_vertical_reach:.0f}px")
    print(f"  Safe vertical distance (80%): {max_vertical_reach * 0.8:.0f}px")
    
    pygame.quit()

if __name__ == "__main__":
    analyze_current_gaps()