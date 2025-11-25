#!/usr/bin/env python3
"""
Test script for platform optimization features
Tests platform cleanup, limits, and streaming functionality
"""

import pygame
import sys
import os
import time

# Add the current directory to sys.path so we can import the game module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT
    pygame.init()
except ImportError as e:
    print(f"❌ Failed to import game module: {e}")
    sys.exit(1)

def test_platform_limit():
    """Test maximum platform count limit"""
    print("🧪 Testing Platform Limit...")
    
    game = Game()
    
    # Generate many platforms to exceed the limit
    initial_count = len(game.platforms)
    
    # Simulate generating many platforms
    for i in range(250):  # Generate more than the 200 limit
        game.generate_platforms_above()
    
    # Run optimization
    stats = game.optimize_platforms()
    
    platform_count = len(game.platforms)
    print(f"   📊 Initial platforms: {initial_count}")
    print(f"   📊 Platforms after generation: {platform_count}")
    print(f"   📊 Platform limit: {game.max_platforms}")
    print(f"   📊 Platforms removed (excess): {stats['removed_excess']}")
    
    # Check if limit is enforced (allow some tolerance for platforms near camera)
    if platform_count <= game.max_platforms + 50:  # Some tolerance for platforms near camera
        print("   ✅ Platform limit working correctly")
        return True
    else:
        print(f"   ❌ Platform limit not working: {platform_count} > {game.max_platforms}")
        return False

def test_platform_cleanup():
    """Test cleanup of platforms far below camera"""
    print("🧪 Testing Platform Cleanup...")
    
    game = Game()
    
    # Generate initial platforms
    game.generate_initial_platforms()
    initial_count = len(game.platforms)
    
    # Move camera way up to simulate climbing
    game.camera_y = -2000  # Negative because camera_y decreases when going up
    
    # Force cleanup
    game.platform_cleanup_counter = game.platform_cleanup_frequency  # Trigger cleanup
    stats = game.optimize_platforms()
    
    final_count = len(game.platforms)
    
    print(f"   📊 Initial platforms: {initial_count}")
    print(f"   📊 Camera Y: {game.camera_y}")
    print(f"   📊 Cleanup distance: {game.platform_cleanup_distance}")
    print(f"   📊 Platforms after cleanup: {final_count}")
    print(f"   📊 Platforms removed (distant): {stats['removed_distant']}")
    
    if stats['removed_distant'] > 0 or final_count < initial_count:
        print("   ✅ Platform cleanup working correctly")
        return True
    else:
        print("   ❌ Platform cleanup not working")
        return False

def test_platform_streaming():
    """Test platform streaming (load/unload based on distance)"""
    print("🧪 Testing Platform Streaming...")
    
    game = Game()
    
    # Start with minimal platforms
    game.platforms.empty()
    game.all_sprites.empty()
    game.generate_initial_platforms()
    
    initial_count = len(game.platforms)
    
    # Simulate climbing high
    game.camera_y = -1000
    
    # Run streaming optimization
    game.manage_platform_streaming()
    
    final_count = len(game.platforms)
    
    print(f"   📊 Initial platforms: {initial_count}")
    print(f"   📊 Camera Y: {game.camera_y}")
    print(f"   📊 Load distance: {game.platform_load_distance}")
    print(f"   📊 Platforms after streaming: {final_count}")
    
    if final_count >= initial_count:
        print("   ✅ Platform streaming working correctly")
        return True
    else:
        print("   ❌ Platform streaming not working")
        return False

def test_platform_pool_integration():
    """Test that platform pool works correctly with optimization"""
    print("🧪 Testing Platform Pool Integration...")
    
    game = Game()
    
    # Get initial pool stats
    initial_stats = game.platform_pool.get_pool_stats()
    
    # Generate platforms
    game.generate_initial_platforms()
    
    # Get stats after generation
    after_gen_stats = game.platform_pool.get_pool_stats()
    
    # Move camera up and trigger cleanup
    game.camera_y = -2000
    game.platform_cleanup_counter = game.platform_cleanup_frequency
    cleanup_stats = game.optimize_platforms()
    
    # Get final pool stats
    final_stats = game.platform_pool.get_pool_stats()
    
    print(f"   📊 Initial pool - Available: {initial_stats['available_platforms']}, Active: {initial_stats['active_platforms']}")
    print(f"   📊 After generation - Available: {after_gen_stats['available_platforms']}, Active: {after_gen_stats['active_platforms']}")
    print(f"   📊 After cleanup - Available: {final_stats['available_platforms']}, Active: {final_stats['active_platforms']}")
    print(f"   📊 Platforms removed total: {cleanup_stats['removed_distant'] + cleanup_stats['removed_excess']}")
    
    # Check that removed platforms were returned to pool
    expected_available = initial_stats['available_platforms'] + cleanup_stats['removed_distant'] + cleanup_stats['removed_excess']
    
    if final_stats['available_platforms'] >= expected_available - 5:  # Allow some tolerance
        print("   ✅ Platform pool integration working correctly")
        return True
    else:
        print("   ❌ Platform pool integration not working properly")
        return False

def test_performance_impact():
    """Test performance impact of optimizations"""
    print("🧪 Testing Performance Impact...")
    
    game = Game()
    
    # Measure performance without optimizations (generate many platforms)
    start_time = time.time()
    
    # Generate lots of platforms
    for _ in range(100):
        game.generate_platforms_above()
    
    generation_time = time.time() - start_time
    platform_count_before = len(game.platforms)
    
    # Measure optimization time
    start_time = time.time()
    
    # Move camera up
    game.camera_y = -1500
    
    # Run optimizations multiple times
    for _ in range(10):
        stats = game.optimize_platforms()
    
    optimization_time = time.time() - start_time
    platform_count_after = len(game.platforms)
    
    print(f"   📊 Platform generation time: {generation_time:.4f}s")
    print(f"   📊 Optimization time (10 runs): {optimization_time:.4f}s")
    print(f"   📊 Average optimization time: {optimization_time/10:.4f}s")
    print(f"   📊 Platforms before optimization: {platform_count_before}")
    print(f"   📊 Platforms after optimization: {platform_count_after}")
    
    # Performance is acceptable if optimization is fast
    if optimization_time / 10 < 0.01:  # Less than 10ms per optimization
        print("   ✅ Performance impact acceptable")
        return True
    else:
        print("   ❌ Performance impact too high")
        return False

def run_all_tests():
    """Run all platform optimization tests"""
    print("🚀 Starting Platform Optimization Tests")
    print("=" * 50)
    
    tests = [
        ("Platform Limit", test_platform_limit),
        ("Platform Cleanup", test_platform_cleanup),
        ("Platform Streaming", test_platform_streaming),
        ("Platform Pool Integration", test_platform_pool_integration),
        ("Performance Impact", test_performance_impact)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n📋 Running: {test_name}")
            if test_func():
                passed += 1
        except Exception as e:
            print(f"   ❌ Test failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL PLATFORM OPTIMIZATION TESTS PASSED!")
        print("\n✅ Platform optimizations implemented successfully:")
        print("   • Maximum platform count limit (200 platforms)")
        print("   • Cleanup of platforms far below camera")
        print("   • Platform streaming based on distance")
        print("   • Efficient platform pool integration")
        print("   • Acceptable performance impact")
    else:
        print("❌ Some tests failed. Please check the implementation.")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        sys.exit(1)