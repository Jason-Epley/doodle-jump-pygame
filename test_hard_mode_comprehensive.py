#!/usr/bin/env python3
"""
Comprehensive test for hard mode platform reachability
"""

import pygame
import os
import sys
import random

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameMode

def test_hard_mode_reachability_comprehensive():
    """Comprehensive test for hard mode platform reachability"""
    print("Comprehensive Hard Mode Reachability Test...")
    print("=" * 60)
    
    # Test multiple game generations
    unreachable_games = 0
    total_tests = 10
    
    for test_num in range(total_tests):
        print(f"\nTest {test_num + 1}/{total_tests}:")
        
        # Create fresh game instance
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        # Get all platforms, sorted by height (lowest to highest)
        platforms = [(p.rect.centerx, p.rect.centery, p.rect.y) for p in game.platforms]
        platforms.sort(key=lambda p: p[2])  # Sort by actual Y position
        
        print(f"  Generated {len(platforms)} platforms")
        
        # Check each consecutive pair
        max_safe_horizontal = 100  # From our calculation (50% of max reach)
        max_safe_vertical = 120    # Reasonable jump height
        
        unreachable_found = False
        
        for i in range(len(platforms) - 1):
            current = platforms[i]
            next_platform = platforms[i + 1]
            
            h_gap = abs(next_platform[0] - current[0])
            v_gap = abs(current[2] - next_platform[2])  # Vertical distance (lower Y = higher platform)
            
            # Check if gap is unreachable
            if h_gap > max_safe_horizontal:
                print(f"    ❌ Platform {i}→{i+1}: H={h_gap:.0f}px (>{max_safe_horizontal}), V={v_gap:.0f}px")
                print(f"       Current: ({current[0]:.0f}, {current[2]:.0f})")
                print(f"       Next:    ({next_platform[0]:.0f}, {next_platform[2]:.0f})")
                unreachable_found = True
            elif v_gap > max_safe_vertical:
                print(f"    ❌ Platform {i}→{i+1}: V={v_gap:.0f}px (>{max_safe_vertical}), H={h_gap:.0f}px")
                print(f"       Current: ({current[0]:.0f}, {current[2]:.0f})")
                print(f"       Next:    ({next_platform[0]:.0f}, {next_platform[2]:.0f})")
                unreachable_found = True
            else:
                print(f"    ✅ Platform {i}→{i+1}: H={h_gap:.0f}px, V={v_gap:.0f}px")
        
        if unreachable_found:
            unreachable_games += 1
            print(f"  ❌ Test {test_num + 1}: UNREACHABLE GAPS FOUND")
        else:
            print(f"  ✅ Test {test_num + 1}: All gaps reachable")
    
    print(f"\n" + "=" * 60)
    print(f"SUMMARY: {unreachable_games}/{total_tests} games had unreachable platforms")
    
    if unreachable_games > 0:
        print(f"⚠️  {unreachable_games * 10}% of hard mode games have unreachable platforms!")
        print("🔧 FIX NEEDED: Reduce hard mode platform spacing")
        return False
    else:
        print("✅ Hard mode platform generation is working correctly")
        return True

def test_specific_hard_mode_scenario():
    """Test the specific scenario from the user's image"""
    print("\n" + "=" * 60)
    print("Testing Specific Hard Mode Scenario...")
    
    # Generate a longer sequence of platforms to find issues
    game = Game()
    game.game_mode = GameMode.HARD
    game.start_game()
    
    # Force generate more platforms upward to simulate gameplay progression
    print("Generating additional platforms...")
    
    # Simulate upward movement by generating more platforms
    for _ in range(10):  # Generate several more platform groups
        # Get highest platform position
        if game.platforms:
            highest_platform = min(game.platforms, key=lambda p: p.rect.y)
            reference_y = highest_platform.rect.y - 100
        else:
            reference_y = -100
        
        # Force platform generation at higher levels
        old_camera = game.camera_y
        game.camera_y = reference_y + 300  # Move camera up to trigger generation
        game.check_platform_generation_needs()
        game.camera_y = old_camera
    
    # Now check all platforms for unreachable gaps
    platforms = [(p.rect.centerx, p.rect.centery, p.rect.y) for p in game.platforms]
    platforms.sort(key=lambda p: p[2])  # Sort by Y position
    
    print(f"Total platforms after generation: {len(platforms)}")
    
    # Find the worst gaps
    worst_horizontal_gap = 0
    worst_vertical_gap = 0
    max_safe_h = 100
    max_safe_v = 120
    
    problem_gaps = []
    
    for i in range(len(platforms) - 1):
        current = platforms[i]
        next_platform = platforms[i + 1]
        
        h_gap = abs(next_platform[0] - current[0])
        v_gap = abs(current[2] - next_platform[2])
        
        worst_horizontal_gap = max(worst_horizontal_gap, h_gap)
        worst_vertical_gap = max(worst_vertical_gap, v_gap)
        
        if h_gap > max_safe_h or v_gap > max_safe_v:
            problem_gaps.append({
                'from': i,
                'to': i + 1,
                'h_gap': h_gap,
                'v_gap': v_gap,
                'from_pos': (current[0], current[2]),
                'to_pos': (next_platform[0], next_platform[2])
            })
    
    print(f"Worst horizontal gap: {worst_horizontal_gap:.0f}px")
    print(f"Worst vertical gap: {worst_vertical_gap:.0f}px")
    print(f"Problem gaps found: {len(problem_gaps)}")
    
    if problem_gaps:
        print("\nProblem gaps:")
        for gap in problem_gaps[:5]:  # Show first 5 problems
            print(f"  Platform {gap['from']}→{gap['to']}: H={gap['h_gap']:.0f}px, V={gap['v_gap']:.0f}px")
            print(f"    From: ({gap['from_pos'][0]:.0f}, {gap['from_pos'][1]:.0f})")
            print(f"    To:   ({gap['to_pos'][0]:.0f}, {gap['to_pos'][1]:.0f})")
        
        return False
    else:
        print("✅ No problematic gaps found")
        return True

if __name__ == "__main__":
    comprehensive_ok = test_hard_mode_reachability_comprehensive()
    specific_ok = test_specific_hard_mode_scenario()
    
    if not comprehensive_ok or not specific_ok:
        print(f"\n🚨 HARD MODE PLATFORM ISSUES DETECTED!")
        print("Recommended fixes:")
        print("1. Reduce max_horizontal_reach from 80px to 60px")
        print("2. Reduce safe_distance from 40px to 30px")
        print("3. Add stricter validation in platform generation")
    else:
        print(f"\n✅ Hard mode platforms appear to be working correctly")
    
    pygame.quit()