#!/usr/bin/env python3
"""
Extended gameplay performance profiler to identify bottlenecks over time.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
import time
import gc
from doodle_jump import Game, GameState, GameMode

class PerformanceProfiler:
    def __init__(self):
        self.frame_times = []
        self.memory_snapshots = []
        self.object_counts = {}
        
    def start_frame(self):
        self.frame_start = time.time()
        
    def end_frame(self):
        frame_time = time.time() - self.frame_start
        self.frame_times.append(frame_time)
        
    def take_snapshot(self, game):
        """Take a performance snapshot"""
        snapshot = {
            'time': time.time(),
            'platforms': len(game.platforms),
            'powerups': len(game.powerups),
            'all_sprites': len(game.all_sprites),
            'visible_platforms': len(game.visible_platforms),
            'particles': len(game.particle_system.particles) if hasattr(game.particle_system, 'particles') else 0,
            'teleport_effects': len(game.teleport_effects),
            'camera_y': game.camera_y,
            'score': game.score
        }
        
        # Check particle system details
        if hasattr(game.particle_system, 'particles'):
            snapshot['particle_details'] = {
                'active': len([p for p in game.particle_system.particles if p.lifetime > 0]),
                'dead': len([p for p in game.particle_system.particles if p.lifetime <= 0])
            }
        
        self.memory_snapshots.append(snapshot)
        
    def get_recent_fps(self, samples=60):
        """Get FPS over recent samples"""
        if len(self.frame_times) < samples:
            samples = len(self.frame_times)
        if samples == 0:
            return 0
        
        recent_times = self.frame_times[-samples:]
        avg_frame_time = sum(recent_times) / len(recent_times)
        return 1.0 / avg_frame_time if avg_frame_time > 0 else 0
        
    def analyze_performance(self):
        """Analyze performance trends"""
        if len(self.memory_snapshots) < 2:
            return
            
        print("\n📈 PERFORMANCE ANALYSIS")
        print("=" * 40)
        
        # FPS analysis
        early_fps = self.get_recent_fps() if len(self.frame_times) > 60 else 0
        print(f"Current FPS: {early_fps:.1f}")
        
        # Memory growth analysis
        first = self.memory_snapshots[0]
        last = self.memory_snapshots[-1]
        
        print(f"\nObject Count Changes:")
        for key in ['platforms', 'powerups', 'particles', 'teleport_effects']:
            if key in first and key in last:
                growth = last[key] - first[key]
                print(f"  {key:15}: {first[key]:4d} → {last[key]:4d} (Δ{growth:+4d})")
        
        # Look for concerning trends
        print(f"\nConcern Analysis:")
        
        if last['particles'] > 1000:
            print(f"  ⚠️  High particle count: {last['particles']}")
            
        if last['platforms'] > 300:
            print(f"  ⚠️  High platform count: {last['platforms']}")
            
        platform_growth = last['platforms'] - first['platforms']
        if platform_growth > 100:
            print(f"  ⚠️  Excessive platform growth: +{platform_growth}")
            
        particle_growth = last['particles'] - first['particles']
        if particle_growth > 500:
            print(f"  ⚠️  Particle system leak: +{particle_growth}")

def simulate_extended_gameplay():
    """Simulate extended gameplay to find performance issues"""
    print("🎮 EXTENDED GAMEPLAY PERFORMANCE TEST")
    print("=" * 50)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING
        game.game_mode = GameMode.NORMAL
        game.init_game_objects()
        
        profiler = PerformanceProfiler()
        
        # Simulate 2+ minutes of gameplay (7200 frames at 60 FPS)
        target_frames = 7200
        frames_per_snapshot = 600  # Every 10 seconds
        
        print(f"Simulating {target_frames} frames ({target_frames/60:.1f} seconds)...")
        
        start_time = time.time()
        
        for frame in range(target_frames):
            profiler.start_frame()
            
            # Simulate game updates without rendering
            if not game.paused:
                # Update sprites
                game.all_sprites.update()
                
                # Simulate doodler movement (ascending over time)
                if frame % 120 == 0:  # Every 2 seconds
                    game.doodler.rect.y -= 50
                    game.update_camera()
                
                # Handle collisions
                game.handle_collisions()
                
                # Platform management
                game.optimize_platforms()
                game.aggressive_sprite_cleanup()
                
                # Update spatial structures (with throttling)
                game.update_spatial_structures()
                
                # Update particle system
                game.particle_system.update()
                
                # Periodic cleanup
                if frame % 1800 == 0:  # Every 30 seconds
                    gc.collect()  # Force garbage collection
            
            profiler.end_frame()
            
            # Take performance snapshots
            if frame % frames_per_snapshot == 0:
                profiler.take_snapshot(game)
                current_fps = profiler.get_recent_fps(60)
                elapsed = time.time() - start_time
                print(f"  Frame {frame:5d} ({elapsed:.1f}s): FPS={current_fps:.1f}, "
                      f"Platforms={len(game.platforms)}, Particles={len(game.particle_system.particles)}")
                
                # Early warning for performance issues
                if current_fps < 45 and frame > 600:  # After 10 seconds, if FPS < 45
                    print(f"  ⚠️  Performance degradation detected!")
        
        total_time = time.time() - start_time
        avg_fps = target_frames / total_time
        
        print(f"\nTest completed in {total_time:.2f}s")
        print(f"Average FPS: {avg_fps:.1f}")
        
        profiler.analyze_performance()
        
        # Detailed analysis of potential issues
        print(f"\n🔍 DETAILED ANALYSIS")
        print("=" * 30)
        
        # Check final state
        final_snapshot = profiler.memory_snapshots[-1]
        
        print(f"Final object counts:")
        print(f"  Platforms: {final_snapshot['platforms']}")
        print(f"  Particles: {final_snapshot['particles']}")
        print(f"  Powerups: {final_snapshot['powerups']}")
        print(f"  Teleport effects: {final_snapshot['teleport_effects']}")
        
        # Performance recommendations
        print(f"\n💡 PERFORMANCE RECOMMENDATIONS")
        print("=" * 35)
        
        if final_snapshot['particles'] > 500:
            print("• Implement more aggressive particle cleanup")
            print("• Reduce particle lifetime or generation rate")
            
        if final_snapshot['platforms'] > 200:
            print("• Increase platform cleanup frequency")
            print("• Reduce platform generation lookahead distance")
            
        if avg_fps < 50:
            print("• Consider reducing visual effects complexity")
            print("• Implement frame rate limiting mechanisms")
            
        # Check for memory leaks
        snapshots = profiler.memory_snapshots
        if len(snapshots) >= 3:
            mid_point = len(snapshots) // 2
            early = snapshots[1]  # Skip first snapshot
            mid = snapshots[mid_point]
            late = snapshots[-1]
            
            print(f"\nMemory leak detection:")
            for key in ['particles', 'platforms', 'powerups']:
                early_val = early.get(key, 0)
                mid_val = mid.get(key, 0)
                late_val = late.get(key, 0)
                
                # Check for consistent growth
                if late_val > mid_val > early_val:
                    growth_rate = (late_val - early_val) / len(snapshots)
                    if growth_rate > 1:  # Growing by more than 1 per snapshot
                        print(f"  ⚠️  {key} leak detected: +{growth_rate:.1f} per 10s")
        
    except Exception as e:
        print(f"Error during extended gameplay test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()

if __name__ == "__main__":
    simulate_extended_gameplay()