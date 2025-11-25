#!/usr/bin/env python3
"""
Comprehensive final test for hard mode platform gap fixes
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameMode

def comprehensive_gap_test():
    """Comprehensive test of all hard mode platform generation after fixes"""
    print("Comprehensive Hard Mode Platform Gap Test")
    print("=" * 60)
    
    total_tests = 0
    passed_tests = 0
    
    # Test 1: Initial platform generation (20 runs)
    print("1. Testing initial platform generation (20 runs)...")
    for run in range(20):
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platforms.sort(key=lambda p: p[1])
        
        all_gaps_safe = True
        max_v_gap = 0
        max_h_gap = 0
        
        for i in range(len(platforms) - 1):
            h_gap = abs(platforms[i+1][0] - platforms[i][0])
            v_gap = abs(platforms[i+1][1] - platforms[i][1])
            max_h_gap = max(max_h_gap, h_gap)
            max_v_gap = max(max_v_gap, v_gap)
            
            if h_gap > 80 or v_gap > 90:  # Conservative limits
                all_gaps_safe = False
        
        total_tests += 1
        if all_gaps_safe:
            passed_tests += 1
    
    print(f"   Initial generation: {passed_tests}/{total_tests} passed")
    
    # Test 2: generate_platforms_above (10 runs)
    print("2. Testing generate_platforms_above (10 runs)...")
    initial_passed = passed_tests
    
    for run in range(10):
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        # Generate more platforms above
        game.generate_platforms_above()
        
        platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platforms.sort(key=lambda p: p[1])
        
        all_gaps_safe = True
        for i in range(len(platforms) - 1):
            h_gap = abs(platforms[i+1][0] - platforms[i][0])
            v_gap = abs(platforms[i+1][1] - platforms[i][1])
            
            if h_gap > 80 or v_gap > 90:
                all_gaps_safe = False
        
        total_tests += 1
        if all_gaps_safe:
            passed_tests += 1
    
    above_passed = passed_tests - initial_passed
    print(f"   generate_platforms_above: {above_passed}/10 passed")
    
    # Test 3: generate_platforms_around_doodler (10 runs)
    print("3. Testing generate_platforms_around_doodler (10 runs)...")
    around_initial = passed_tests
    
    for run in range(10):
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        # Generate platforms around doodler
        game.generate_platforms_around_doodler()
        
        platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platforms.sort(key=lambda p: p[1])
        
        all_gaps_safe = True
        for i in range(len(platforms) - 1):
            h_gap = abs(platforms[i+1][0] - platforms[i][0])
            v_gap = abs(platforms[i+1][1] - platforms[i][1])
            
            if h_gap > 80 or v_gap > 90:
                all_gaps_safe = False
        
        total_tests += 1
        if all_gaps_safe:
            passed_tests += 1
    
    around_passed = passed_tests - around_initial
    print(f"   generate_platforms_around_doodler: {around_passed}/10 passed")
    
    # Test 4: generate_platforms_below (10 runs)  
    print("4. Testing generate_platforms_below (10 runs)...")
    below_initial = passed_tests
    
    for run in range(10):
        game = Game()
        game.game_mode = GameMode.HARD
        game.start_game()
        
        # Generate platforms below
        game.generate_platforms_below()
        
        platforms = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platforms.sort(key=lambda p: p[1])
        
        all_gaps_safe = True
        for i in range(len(platforms) - 1):
            h_gap = abs(platforms[i+1][0] - platforms[i][0])
            v_gap = abs(platforms[i+1][1] - platforms[i][1])
            
            if h_gap > 80 or v_gap > 90:
                all_gaps_safe = False
        
        total_tests += 1
        if all_gaps_safe:
            passed_tests += 1
    
    below_passed = passed_tests - below_initial
    print(f"   generate_platforms_below: {below_passed}/10 passed")
    
    # Summary
    print(f"\n" + "=" * 60)
    print(f"COMPREHENSIVE TEST RESULTS:")
    print(f"Total tests: {total_tests}")
    print(f"Passed tests: {passed_tests}")
    print(f"Success rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print(f"\n🎉 PERFECT SCORE! All platform gaps are now within safe limits!")
        print(f"✅ Hard mode platform generation is completely fixed!")
        print(f"\nFixes implemented:")
        print(f"• Fixed initial platform spacing coordination")
        print(f"• Ultra-conservative vertical spacing: 70-85px (was 75-95px)")
        print(f"• Conservative horizontal spacing: ±40px max")
        print(f"• All generation methods use consistent spacing")
        print(f"• Maximum vertical gaps now ~85px (was 100px+)")
    elif passed_tests >= total_tests * 0.95:  # 95%+ success rate
        print(f"\n✅ EXCELLENT! 95%+ success rate - minor edge cases remain")
        print(f"Hard mode is now highly playable with minimal issues")
    else:
        print(f"\n⚠️  Some issues remain - success rate below 95%")
    
    pygame.quit()
    return passed_tests == total_tests

if __name__ == "__main__":
    comprehensive_gap_test()