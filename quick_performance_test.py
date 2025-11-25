#!/usr/bin/env python3
"""
Quick performance validation test.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
import time
from doodle_jump import Game, GameState, GameMode

def quick_performance_test():
    """Quick test to validate performance improvements"""
    print("⚡ QUICK PERFORMANCE VALIDATION")
    print("=" * 35)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING
        game.game_mode = GameMode.NORMAL
        game.init_game_objects()
        
        print(f"Initial settings:")
        print(f"  Max platforms: {game.max_platforms}")
        print(f"  Cleanup frequency: {game.platform_cleanup_frequency} frames")
        print(f"  Cleanup distance: {game.platform_cleanup_distance:.0f} pixels")
        
        # Simulate 90 seconds of gameplay
        frames = 5400
        start_time = time.time()
        
        platform_counts = []
        
        for frame in range(frames):
            # Simulate doodler ascending
            if frame % 60 == 0:  # Every second
                game.doodler.rect.y -= 40
                game.update_camera()
            
            # Run optimizations
            stats = game.optimize_platforms()
            game.update_spatial_structures()
            
            # Track platform count every 5 seconds
            if frame % 300 == 0:
                count = len(game.platforms)
                platform_counts.append(count)
                elapsed = frame / 60
                print(f"  {elapsed:4.0f}s: {count:3d} platforms")
                
                if count > game.max_platforms * 1.5:
                    print(f"    ⚠️  Platform count too high!")
        
        total_time = time.time() - start_time
        fps = frames / total_time
        
        print(f"\nResults:")
        print(f"  Simulation FPS: {fps:.1f}")
        print(f"  Final platform count: {platform_counts[-1] if platform_counts else 0}")
        print(f"  Max platform count: {max(platform_counts) if platform_counts else 0}")
        print(f"  Platform count stable: {'Yes' if max(platform_counts) <= game.max_platforms * 1.2 else 'No'}")
        
        # Success criteria
        success = (
            fps >= 1000 and  # Simulation should be very fast
            max(platform_counts) <= game.max_platforms * 1.2 and  # Platform count controlled
            platform_counts[-1] <= game.max_platforms  # Final count within limit
        )
        
        return success
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = quick_performance_test()
    print(f"\n{'✅ Performance optimizations working' if success else '❌ Performance issues remain'}")