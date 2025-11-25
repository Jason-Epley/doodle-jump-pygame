#!/usr/bin/env python3
"""
Stress test platform overlap prevention with many platforms
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, PlatformType
import random

def test_overlap_stress():
    """Stress test overlap prevention with many platforms"""
    print("🔥 PLATFORM OVERLAP STRESS TEST")
    print("=" * 50)
    
    game = Game()
    
    # Test with maximum platforms in hard mode
    print("\n💪 Stress Test: Maximum platforms in confined space")
    game.game_mode = GameMode.HARD  # Only 4 platforms allowed
    game.platforms.empty()
    
    # Manually try to create many platforms in a small area
    test_area_platforms = []
    overlap_attempts = 0
    successful_placements = 0
    
    # Try to place 20 platforms in a 200x200 area (should be impossible without overlap prevention)
    base_x, base_y = 300, 300
    area_size = 200
    
    for i in range(20):
        # Random position in confined area
        x = base_x + random.randint(0, area_size)
        y = base_y + random.randint(0, area_size)
        
        # Check if this would overlap
        would_overlap = game.check_platform_overlap(x, y)
        
        if would_overlap:
            overlap_attempts += 1
            # Try to find safe position
            safe_x, safe_y = game.find_non_overlapping_position(x, y)
            
            # Test if the safe position is actually safe
            if not game.check_platform_overlap(safe_x, safe_y):
                # Add platform to our test list and game
                platform = game.platform_pool.get_platform(safe_x, safe_y, PlatformType.STATIC, game)
                game.platforms.add(platform)
                test_area_platforms.append(platform)
                successful_placements += 1
        else:
            # Direct placement
            platform = game.platform_pool.get_platform(x, y, PlatformType.STATIC, game)
            game.platforms.add(platform)
            test_area_platforms.append(platform)
            successful_placements += 1
    
    print(f"   📊 Confined Area Test Results:")
    print(f"      Overlap conflicts detected: {overlap_attempts}")
    print(f"      Successful placements: {successful_placements}")
    print(f"      Platforms created: {len(test_area_platforms)}")
    
    # Verify no overlaps in final result
    final_overlaps = 0
    for i, p1 in enumerate(test_area_platforms):
        for j, p2 in enumerate(test_area_platforms):
            if i != j and p1.rect.colliderect(p2.rect):
                final_overlaps += 1
                print(f"      ❌ Final overlap: Platform {i} and {j}")
    
    if final_overlaps == 0:
        print(f"   ✅ No overlaps in final configuration!")
    else:
        print(f"   ❌ {final_overlaps} overlaps remain in final configuration")
    
    # Test rapid generation
    print(f"\n⚡ Rapid Generation Test:")
    game.platforms.empty()
    
    # Generate platforms rapidly
    rapid_overlaps = 0
    rapid_platforms = 0
    
    for mode in [GameMode.NORMAL, GameMode.HARD, GameMode.TYPING]:
        game.game_mode = mode
        game.platforms.empty()
        
        # Generate initial platforms multiple times
        for _ in range(3):
            game.generate_initial_platforms()
        
        # Generate ongoing platforms multiple times  
        for _ in range(3):
            if len(game.platforms) > 0:
                game.generate_platforms_above()
        
        # Count platforms and check for overlaps
        platforms = list(game.platforms)
        rapid_platforms += len(platforms)
        
        for i, p1 in enumerate(platforms):
            for j, p2 in enumerate(platforms):
                if i != j and p1.rect.colliderect(p2.rect):
                    rapid_overlaps += 1
    
    print(f"   📊 Rapid Generation Results:")
    print(f"      Total platforms generated: {rapid_platforms}")
    print(f"      Overlaps found: {rapid_overlaps}")
    
    if rapid_overlaps == 0:
        print(f"   ✅ No overlaps during rapid generation!")
    else:
        print(f"   ❌ {rapid_overlaps} overlaps found during rapid generation")
    
    # Edge case testing
    print(f"\n🎯 Edge Case Testing:")
    game.platforms.empty()
    
    # Test platform at screen edges
    edge_cases = [
        (0, 100),     # Left edge
        (750, 100),   # Right edge  
        (400, 0),     # Top edge
        (400, 580),   # Bottom edge
        (0, 0),       # Top-left corner
        (750, 580),   # Bottom-right corner
    ]
    
    edge_overlaps = 0
    edge_platforms = []
    
    for x, y in edge_cases:
        safe_x, safe_y = game.find_non_overlapping_position(x, y)
        
        if not game.check_platform_overlap(safe_x, safe_y):
            platform = game.platform_pool.get_platform(safe_x, safe_y, PlatformType.STATIC, game)
            game.platforms.add(platform)
            edge_platforms.append(platform)
    
    # Check edge platforms for overlaps
    for i, p1 in enumerate(edge_platforms):
        for j, p2 in enumerate(edge_platforms):
            if i != j and p1.rect.colliderect(p2.rect):
                edge_overlaps += 1
    
    print(f"   📊 Edge Case Results:")
    print(f"      Edge positions tested: {len(edge_cases)}")
    print(f"      Platforms placed: {len(edge_platforms)}")
    print(f"      Overlaps found: {edge_overlaps}")
    
    if edge_overlaps == 0:
        print(f"   ✅ All edge cases handled without overlaps!")
    else:
        print(f"   ❌ {edge_overlaps} overlaps found in edge cases")
    
    # Final summary
    total_tests = 3
    passed_tests = 0
    
    if final_overlaps == 0:
        passed_tests += 1
    if rapid_overlaps == 0:
        passed_tests += 1
    if edge_overlaps == 0:
        passed_tests += 1
    
    print(f"\n" + "=" * 50)
    print("🏆 STRESS TEST SUMMARY:")
    print(f"   Confined Area Test: {'✅ PASSED' if final_overlaps == 0 else '❌ FAILED'}")
    print(f"   Rapid Generation Test: {'✅ PASSED' if rapid_overlaps == 0 else '❌ FAILED'}")
    print(f"   Edge Case Test: {'✅ PASSED' if edge_overlaps == 0 else '❌ FAILED'}")
    
    success_rate = (passed_tests / total_tests) * 100
    print(f"\n📊 Stress Test Success Rate: {success_rate:.1f}% ({passed_tests}/{total_tests})")
    
    if success_rate == 100:
        print("🎉 PERFECT! Overlap prevention system handles all stress conditions!")
    elif success_rate >= 66:
        print("👍 GOOD! System handles most stress conditions well")
    else:
        print("⚠️  System may need improvements for high-stress scenarios")

if __name__ == "__main__":
    try:
        random.seed(123)  # Consistent results
        test_overlap_stress()
    except Exception as e:
        print(f"\n💥 Stress test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)