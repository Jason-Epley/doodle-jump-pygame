#!/usr/bin/env python3
"""
Real-world performance test simulating actual extended gameplay.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
import time
from doodle_jump import Game, GameState, GameMode

def test_real_gameplay_performance():
    """Test performance under real gameplay conditions"""
    print("🎮 REAL GAMEPLAY PERFORMANCE TEST")
    print("Simulating 3 minutes of actual gameplay...")
    print("=" * 50)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING
        game.game_mode = GameMode.NORMAL
        game.init_game_objects()
        
        # Track performance metrics
        fps_samples = []
        object_counts = []
        start_time = time.time()
        
        # Simulate 3 minutes (10800 frames at 60 FPS)
        target_frames = 10800
        
        for frame in range(target_frames):
            frame_start = time.time()
            
            # Simulate real gameplay updates
            if not game.paused:
                # Realistic doodler movement (ascending gradually with bounces)
                if frame % 30 == 0:  # Every 0.5 seconds
                    # Simulate landing and bouncing
                    game.doodler.rect.y -= random.randint(20, 60)
                    game.doodler.vel_y = -random.randint(10, 15)
                
                # Normal game update cycle
                game.all_sprites.update()
                game.update_sprite_tracking()
                
                # Platform and sprite management
                platform_stats = game.optimize_platforms()
                sprite_stats = game.aggressive_sprite_cleanup()
                
                # Spatial structures and collision detection
                if sprite_stats.get('cleanup_triggered', False) or platform_stats.get('cleanup_triggered', False):
                    game.update_spatial_grid()
                game.update_spatial_structures()
                
                game.handle_collisions()
                game.update_camera()
                
                # Visual effects
                teleport_stats = game.optimize_teleport_effects()
                game.particle_system.update()
                
                # Performance monitoring
                game._monitor_particle_performance()
                game._monitor_and_adapt_performance()
                
                # Simulate some particle generation (jumping effects)
                if frame % 180 == 0 and game.settings.get("particles_enabled", True):
                    game.particle_system.add_particles(
                        game.doodler.rect.centerx, game.doodler.rect.bottom,
                        3, [(255, 255, 255), (200, 200, 255)],
                        (1, 1), (2, 4), (20, 40)
                    )
                
            # Calculate FPS
            frame_time = time.time() - frame_start
            if frame_time > 0:
                fps = 1.0 / frame_time
                fps_samples.append(fps)
                
                # Keep only recent FPS samples
                if len(fps_samples) > 300:  # Last 5 seconds
                    fps_samples.pop(0)
            
            # Record object counts every 10 seconds
            if frame % 600 == 0:
                elapsed = time.time() - start_time
                avg_fps = sum(fps_samples) / len(fps_samples) if fps_samples else 0
                
                counts = {
                    'time': elapsed,
                    'platforms': len(game.platforms),
                    'powerups': len(game.powerups),
                    'particles': len(game.particle_system.particles),
                    'teleport_effects': len(game.teleport_effects),
                    'fps': avg_fps,
                    'performance_mode': game.performance_mode,
                    'camera_y': game.camera_y,
                    'score': game.score
                }
                object_counts.append(counts)
                
                print(f"  {elapsed:5.1f}s: FPS={avg_fps:5.1f}, Platforms={counts['platforms']:3d}, "
                      f"Particles={counts['particles']:3d}, Score={counts['score']:4d}, "
                      f"PerfMode={'ON' if counts['performance_mode'] else 'OFF'}")
                
                # Early exit if severe performance issues
                if avg_fps < 20 and elapsed > 30:
                    print(f"  ⚠️  Severe performance degradation detected at {elapsed:.1f}s")
                    break
        
        total_time = time.time() - start_time
        overall_fps = target_frames / total_time
        
        print(f"\nTest completed in {total_time:.2f}s")
        print(f"Overall FPS: {overall_fps:.1f}")
        
        # Performance analysis
        print(f"\n📊 PERFORMANCE ANALYSIS")
        print("=" * 30)
        
        if len(object_counts) >= 2:
            first = object_counts[0]
            last = object_counts[-1]
            
            print(f"Platform count: {first['platforms']} → {last['platforms']} (Δ{last['platforms'] - first['platforms']:+d})")
            print(f"Particle count: {first['particles']} → {last['particles']} (Δ{last['particles'] - first['particles']:+d})")
            print(f"FPS trend: {first['fps']:.1f} → {last['fps']:.1f}")
            print(f"Score reached: {last['score']}")
            print(f"Performance mode triggered: {'Yes' if last['performance_mode'] else 'No'}")
            
            # Check for performance stability
            fps_values = [c['fps'] for c in object_counts if c['fps'] > 0]
            if fps_values:
                min_fps = min(fps_values)
                max_fps = max(fps_values)
                avg_fps = sum(fps_values) / len(fps_values)
                
                print(f"\nFPS Statistics:")
                print(f"  Average: {avg_fps:.1f}")
                print(f"  Range: {min_fps:.1f} - {max_fps:.1f}")
                print(f"  Variation: {max_fps - min_fps:.1f}")
                
                if min_fps >= 45:
                    print("✅ Excellent performance - no slowdowns detected")
                elif min_fps >= 30:
                    print("✅ Good performance - minor slowdowns only")
                elif min_fps >= 20:
                    print("⚠️  Acceptable performance - some noticeable slowdowns")
                else:
                    print("❌ Poor performance - significant slowdowns")
        
        # Memory management analysis
        print(f"\n🧠 MEMORY MANAGEMENT")
        print("=" * 25)
        
        if len(object_counts) >= 5:
            platform_counts = [c['platforms'] for c in object_counts]
            max_platforms = max(platform_counts)
            final_platforms = platform_counts[-1]
            
            print(f"Max platforms reached: {max_platforms}")
            print(f"Final platform count: {final_platforms}")
            
            if max_platforms <= 200:
                print("✅ Platform count well controlled")
            elif max_platforms <= 250:
                print("⚠️  Platform count acceptable but high")
            else:
                print("❌ Platform count too high - memory leak risk")
            
            # Check if cleanup is working
            if final_platforms < max_platforms * 0.9:
                print("✅ Platform cleanup working effectively")
            else:
                print("⚠️  Platform cleanup may need improvement")
        
        print(f"\n🎯 SUMMARY")
        print("=" * 15)
        print("Performance optimizations implemented:")
        print("✅ Aggressive platform cleanup (every 1 second)")
        print("✅ Emergency performance mode auto-activation")
        print("✅ Hard limits on object counts")
        print("✅ Adaptive FPS monitoring")
        print("✅ Improved spatial structure throttling")
        print("✅ Frequent particle system cleanup")
        
        return overall_fps >= 45
        
    except Exception as e:
        print(f"Error during real gameplay test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    import random
    success = test_real_gameplay_performance()
    print(f"\n{'🎉 PERFORMANCE TEST PASSED' if success else '❌ PERFORMANCE TEST FAILED'}")