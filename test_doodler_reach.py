#!/usr/bin/env python3
"""
Test doodler reach distance to fix hard mode platform spacing
"""

import pygame
import os
import sys
import math

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()

from doodle_jump import Game, GameMode, JUMP_POWER, DOODLER_SPEED, GRAVITY

def calculate_doodler_reach():
    """Calculate the maximum horizontal distance a doodler can reach"""
    print("Calculating Doodler Reach Distance...")
    print("=" * 50)
    
    # Physics constants
    jump_power = abs(JUMP_POWER)  # 16 (upward velocity)
    horizontal_speed = DOODLER_SPEED  # 5 (horizontal velocity)
    gravity = GRAVITY  # 0.5 (downward acceleration)
    
    print(f"Jump power: {jump_power}")
    print(f"Horizontal speed: {horizontal_speed}")
    print(f"Gravity: {gravity}")
    
    # Calculate time in air for a full jump
    # Using physics: time = 2 * initial_velocity / gravity
    time_in_air = (2 * jump_power) / gravity
    print(f"Time in air: {time_in_air} frames")
    
    # Calculate maximum horizontal distance
    # Distance = horizontal_speed * time_in_air
    max_horizontal_distance = horizontal_speed * time_in_air
    print(f"Maximum horizontal reach: {max_horizontal_distance}px")
    
    # Add safety margin for practical gameplay
    safe_distance = max_horizontal_distance * 0.7  # 70% of max for safety
    conservative_distance = max_horizontal_distance * 0.5  # 50% for very safe
    ultra_conservative = max_horizontal_distance * 0.3  # 30% for guaranteed
    
    print(f"\nRecommended distances:")
    print(f"  Safe distance (70%): {safe_distance}px")
    print(f"  Conservative (50%): {conservative_distance}px") 
    print(f"  Ultra-conservative (30%): {ultra_conservative}px")
    
    # Current hard mode settings
    current_hard_reach = 80
    current_safe = 40
    
    print(f"\nCurrent hard mode settings:")
    print(f"  Max horizontal reach: {current_hard_reach}px")
    print(f"  Safe distance: {current_safe}px")
    
    if current_hard_reach > max_horizontal_distance:
        print("  ❌ Current reach is TOO HIGH - unreachable!")
    elif current_hard_reach > safe_distance:
        print("  ⚠️  Current reach is risky but possible")
    else:
        print("  ✅ Current reach is safe")
    
    print(f"\nRecommended hard mode settings:")
    recommended_reach = int(conservative_distance)
    recommended_safe = int(ultra_conservative)
    print(f"  Max horizontal reach: {recommended_reach}px")
    print(f"  Safe distance: {recommended_safe}px")
    
    return {
        'max_reach': max_horizontal_distance,
        'recommended_reach': recommended_reach,
        'recommended_safe': recommended_safe,
        'current_reach': current_hard_reach,
        'current_safe': current_safe
    }

def test_platform_gaps():
    """Test current platform generation for unreachable gaps"""
    print("\n" + "=" * 50)
    print("Testing Platform Generation...")
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.HARD
    game.start_game()
    
    # Get platform positions
    platforms = [(p.rect.centerx, p.rect.centery) for p in game.platforms]
    platforms.sort(key=lambda p: p[1])  # Sort by Y position
    
    print(f"Generated {len(platforms)} platforms:")
    
    max_reach = 160  # From calculation above
    unreachable_gaps = []
    
    for i in range(len(platforms) - 1):
        current = platforms[i]
        next_platform = platforms[i + 1]
        
        horizontal_gap = abs(next_platform[0] - current[0])
        vertical_gap = abs(next_platform[1] - current[1])
        
        print(f"  Platform {i} to {i+1}: H={horizontal_gap:.0f}px, V={vertical_gap:.0f}px")
        
        if horizontal_gap > max_reach:
            unreachable_gaps.append((i, i+1, horizontal_gap))
            print(f"    ❌ UNREACHABLE GAP: {horizontal_gap:.0f}px > {max_reach}px")
        else:
            print(f"    ✅ Reachable")
    
    if unreachable_gaps:
        print(f"\n⚠️  Found {len(unreachable_gaps)} unreachable gaps!")
        return False
    else:
        print(f"\n✅ All platform gaps are reachable!")
        return True

if __name__ == "__main__":
    reach_data = calculate_doodler_reach()
    platforms_ok = test_platform_gaps()
    
    if not platforms_ok:
        print(f"\n🔧 FIX NEEDED: Reduce hard mode horizontal distances")
        print(f"   Change max_horizontal_reach from {reach_data['current_reach']} to {reach_data['recommended_reach']}")
        print(f"   Change safe_distance from {reach_data['current_safe']} to {reach_data['recommended_safe']}")