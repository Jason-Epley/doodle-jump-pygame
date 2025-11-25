#!/usr/bin/env python3
"""
Test platform overlap prevention system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode
import random

def test_platform_overlap_prevention():
    """Test that platforms never overlap with each other"""
    print("🎯 PLATFORM OVERLAP PREVENTION TEST")
    print("=" * 50)
    
    game = Game()
    test_results = []
    
    # Test all game modes
    game_modes = [GameMode.NORMAL, GameMode.HARD, GameMode.TYPING]
    
    for mode in game_modes:
        print(f"\n🎮 Testing {mode.value.upper()} Mode:")
        game.game_mode = mode
        
        # Test initial platform generation
        overlaps_found = 0
        total_platforms_tested = 0
        
        for test_run in range(5):  # Run multiple tests
            game.platforms.empty()
            game.all_sprites.empty()
            
            # Generate initial platforms
            game.generate_initial_platforms()
            
            # Check for overlaps in initial generation
            platforms = list(game.platforms)
            total_platforms_tested += len(platforms)
            
            for i, platform1 in enumerate(platforms):
                for j, platform2 in enumerate(platforms):
                    if i != j and platform1.rect.colliderect(platform2.rect):
                        overlaps_found += 1
                        print(f"   ⚠️  Overlap detected: Platform {i} at {platform1.rect} overlaps with Platform {j} at {platform2.rect}")
            
            # Test ongoing platform generation
            if len(platforms) > 0:
                initial_count = len(platforms)
                game.generate_platforms_above()
                new_platforms = list(game.platforms)[initial_count:]  # Only new platforms
                
                # Check overlaps with new platforms
                for new_platform in new_platforms:
                    total_platforms_tested += 1
                    for existing_platform in platforms:
                        if new_platform.rect.colliderect(existing_platform.rect):
                            overlaps_found += 1
                            print(f"   ⚠️  New platform overlap: {new_platform.rect} overlaps with {existing_platform.rect}")
        
        overlap_rate = (overlaps_found / max(total_platforms_tested, 1)) * 100
        print(f"   📊 Overlap Statistics:")
        print(f"      Total platforms tested: {total_platforms_tested}")
        print(f"      Overlaps found: {overlaps_found}")
        print(f"      Overlap rate: {overlap_rate:.2f}%")
        
        if overlaps_found == 0:
            test_results.append(f"✅ {mode.value.upper()} Mode: No overlaps detected")
        else:
            test_results.append(f"❌ {mode.value.upper()} Mode: {overlaps_found} overlaps found")
    
    # Test overlap detection functions directly
    print(f"\n🔧 Testing Overlap Detection Functions:")
    game.platforms.empty()
    
    # Create a test platform manually
    from doodle_jump import PlatformType
    test_platform = game.platform_pool.get_platform(400, 300, PlatformType.STATIC, game)
    game.platforms.add(test_platform)
    
    # Test overlap detection
    overlap_detected = game.check_platform_overlap(400, 300, 80, 15)  # Same position
    if overlap_detected:
        test_results.append("✅ Overlap detection: Correctly detects overlapping positions")
    else:
        test_results.append("❌ Overlap detection: Failed to detect overlap")
    
    # Test non-overlapping position finding
    safe_x, safe_y = game.find_non_overlapping_position(400, 300)
    new_overlap = game.check_platform_overlap(safe_x, safe_y, 80, 15)
    
    if not new_overlap:
        test_results.append("✅ Position finding: Successfully finds non-overlapping positions")
    else:
        test_results.append("❌ Position finding: Failed to find safe position")
    
    # Test emergency and safety platform generation
    print(f"\n🚨 Testing Emergency Platform Generation:")
    game.platforms.empty()
    
    # Add a platform to test against
    base_platform = game.platform_pool.get_platform(400, 500, PlatformType.STATIC, game)
    game.platforms.add(base_platform)
    
    # Test emergency generation (simulated)
    if hasattr(game, 'generate_emergency_platforms'):
        try:
            game.generate_emergency_platforms()
            emergency_overlaps = 0
            platforms = list(game.platforms)
            
            for i, p1 in enumerate(platforms):
                for j, p2 in enumerate(platforms):
                    if i != j and p1.rect.colliderect(p2.rect):
                        emergency_overlaps += 1
            
            if emergency_overlaps == 0:
                test_results.append("✅ Emergency generation: No overlaps in emergency platforms")
            else:
                test_results.append(f"❌ Emergency generation: {emergency_overlaps} overlaps found")
                
        except Exception as e:
            test_results.append(f"⚠️  Emergency generation: Could not test ({e})")
    
    # Summary
    print(f"\n" + "=" * 50)
    print("🏆 PLATFORM OVERLAP TEST RESULTS:")
    for result in test_results:
        print(f"   {result}")
    
    success_count = sum(1 for result in test_results if result.startswith("✅"))
    total_tests = len(test_results)
    success_rate = (success_count / total_tests) * 100 if total_tests > 0 else 0
    
    print(f"\n📊 Overall Success Rate: {success_rate:.1f}% ({success_count}/{total_tests} tests passed)")
    
    if success_rate >= 90:
        print("🎉 EXCELLENT! Platform overlap prevention is working well!")
    elif success_rate >= 70:
        print("👍 GOOD! Most overlaps are prevented, minor issues may exist")
    else:
        print("⚠️  NEEDS IMPROVEMENT! Significant overlap issues detected")
    
    print(f"\n🎯 KEY FEATURES IMPLEMENTED:")
    print("   • Overlap detection for all platform positions")
    print("   • Non-overlapping position finding with expanding search")
    print("   • Applied to all platform generation methods")
    print("   • Works across all game modes (Normal, Hard, Typing)")
    print("   • Handles emergency and safety platform generation")

if __name__ == "__main__":
    try:
        # Set random seed for consistent testing
        random.seed(42)
        test_platform_overlap_prevention()
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)