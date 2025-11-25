#!/usr/bin/env python3
"""
Test script specifically for Hard Mode reachability improvements
"""

import pygame
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_hard_mode_reachability():
    """Test that Hard Mode platforms are now properly reachable"""
    print("🎮 Testing Hard Mode Reachability Improvements")
    print("=" * 55)
    
    from doodle_jump import Game, GameMode
    
    # Initialize pygame
    pygame.init()
    
    # Test Hard Mode specifically
    print("🎯 Hard Mode Reachability Analysis:")
    print("-" * 40)
    
    total_unreachable_gaps = 0
    total_tests = 10
    
    for test_run in range(total_tests):
        # Create game instance for Hard Mode
        game = Game()
        game.game_mode = GameMode.HARD
        game.set_platform_limits_for_mode()
        game.init_game_objects()
        
        print(f"\n  Test Run {test_run + 1}:")
        print(f"    Platform limit: {game.max_platforms}")
        print(f"    Initial platforms: {len(game.platforms)}")
        
        # Generate several cycles of platforms
        for cycle in range(5):
            if len(game.platforms) < game.max_platforms - 2:
                game.generate_platforms_above()
        
        print(f"    Total platforms after generation: {len(game.platforms)}")
        
        # Analyze reachability
        platforms_list = list(game.platforms)
        platforms_list.sort(key=lambda p: p.rect.y, reverse=True)  # Bottom to top
        
        unreachable_gaps = 0
        max_horizontal_reach = 140  # Hard Mode reach
        max_vertical_reach = 130    # Hard Mode reach
        
        for i in range(1, len(platforms_list)):
            curr_platform = platforms_list[i]
            prev_platform = platforms_list[i-1]
            
            horizontal_distance = abs(curr_platform.rect.centerx - prev_platform.rect.centerx)
            vertical_distance = abs(curr_platform.rect.centery - prev_platform.rect.centery)
            
            if horizontal_distance > max_horizontal_reach or vertical_distance > max_vertical_reach:
                unreachable_gaps += 1
        
        total_unreachable_gaps += unreachable_gaps
        
        print(f"    Unreachable gaps found: {unreachable_gaps}")
        
        # Test emergency platform system
        doodler_x = game.doodler.rect.centerx
        doodler_y = game.doodler.rect.y
        
        # Count reachable platforms from doodler position
        reachable_from_doodler = 0
        for platform in game.platforms:
            h_dist = abs(platform.rect.centerx - doodler_x)
            v_dist = abs(platform.rect.centery - doodler_y)
            if h_dist <= max_horizontal_reach and v_dist <= max_vertical_reach:
                reachable_from_doodler += 1
        
        print(f"    Platforms reachable from doodler: {reachable_from_doodler}")
        
        # Test emergency system if needed
        if reachable_from_doodler <= 2:
            print("    🚨 Testing emergency platform generation...")
            initial_platform_count = len(game.platforms)
            game.emergency_platform_check()
            after_emergency_count = len(game.platforms)
            print(f"    Emergency platforms added: {after_emergency_count - initial_platform_count}")
        
        # Test smart positioning parameters
        smart_x = game.get_smart_horizontal_position(200, 100, ensure_reachable=True)
        distance_from_ref = abs(smart_x - 200)
        print(f"    Smart positioning distance: {distance_from_ref}px (should be ≤ 70px for safety)")
        
    # Calculate overall results
    avg_unreachable_gaps = total_unreachable_gaps / total_tests
    
    print(f"\n📊 Hard Mode Reachability Results:")
    print("=" * 40)
    print(f"Total test runs: {total_tests}")
    print(f"Total unreachable gaps: {total_unreachable_gaps}")
    print(f"Average unreachable gaps per run: {avg_unreachable_gaps:.1f}")
    
    # Determine improvement score
    if avg_unreachable_gaps == 0:
        score = "🏆 PERFECT - No unreachable gaps!"
    elif avg_unreachable_gaps <= 0.5:
        score = "✅ EXCELLENT - Minimal unreachable gaps"
    elif avg_unreachable_gaps <= 1.0:
        score = "✅ GOOD - Some minor gaps"
    elif avg_unreachable_gaps <= 2.0:
        score = "⚠️ FAIR - Noticeable gaps but playable"
    else:
        score = "❌ POOR - Too many unreachable gaps"
    
    print(f"Reachability Score: {score}")
    
    print(f"\n🔧 Hard Mode Improvements Made:")
    print("-" * 40)
    print("✅ Platform limit increased: 4 → 6 platforms")
    print("✅ Initial platforms increased: 1 → 2 platforms")
    print("✅ Ongoing generation increased: 1 → 2 platforms per cycle")
    print("✅ Vertical spacing more conservative: 100-120px → 85-105px (initial), 100-120px → 85-105px (ongoing)")
    print("✅ Horizontal reach more conservative: 160px → 140px max")
    print("✅ Smart positioning safer: 120px → 100px challenge, 80px → 70px safe")
    print("✅ Emergency threshold more generous: 1 → 2 reachable platforms")
    print("✅ Dedicated Hard Mode parameters in smart positioning")
    
    print(f"\n🎯 Expected Benefits:")
    print("-" * 40)
    print("• More platforms on screen = better reachability chains")
    print("• Closer vertical spacing = easier jumps")
    print("• More conservative horizontal distances = reliable reaches")
    print("• More generous emergency system = fewer impossible situations")
    print("• Hard Mode maintains challenge through limited platforms + special platform types")
    
    pygame.quit()
    
    print(f"\n🎮 Hard Mode Reachability Test Complete!")
    return avg_unreachable_gaps <= 1.0  # Success if average ≤ 1 unreachable gap

if __name__ == "__main__":
    success = test_hard_mode_reachability()
    sys.exit(0 if success else 1)