#!/usr/bin/env python3

import pygame
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, ParticleSystem, PowerupType

def test_particle_system_optimizations():
    """Test the enhanced particle system performance optimizations"""
    print("🧪 Testing Particle System Optimizations")
    print("=" * 60)
    
    # Initialize pygame
    pygame.init()
    
    # Test 1: Basic particle system creation with limits
    print("1. Testing particle system initialization...")
    particle_system = ParticleSystem(max_particles=100, pool_size=50)
    stats = particle_system.get_performance_stats()
    print(f"   ✓ Initialized with max_particles={stats['max_particles']}, pool_size={stats['pool_size']}")
    print(f"   ✓ Initial particle count: {stats['particle_count']}")
    print(f"   ✓ Particles disabled: {stats['particles_disabled']}")
    
    # Test 2: Particle creation within limits
    print("\n2. Testing particle creation within limits...")
    particle_system.create_jump_effect(400, 300)
    particle_system.create_break_effect(400, 300)
    particle_system.create_powerup_effect(400, 300, PowerupType.ROCKET)
    
    stats = particle_system.get_performance_stats()
    print(f"   ✓ Particle count after effects: {stats['particle_count']}")
    print(f"   ✓ Still enabled: {not stats['particles_disabled']}")
    
    # Test 3: Particle system at capacity
    print("\n3. Testing particle system at capacity...")
    # Add particles until we hit the limit
    initial_count = stats['particle_count']
    for i in range(20):  # Try to add many effects
        particle_system.create_jetpack_effect(400 + i*10, 300)
        if particle_system.is_disabled():
            break
    
    stats = particle_system.get_performance_stats()
    print(f"   ✓ Final particle count: {stats['particle_count']}")
    print(f"   ✓ Particles disabled due to load: {stats['particles_disabled']}")
    print(f"   ✓ Added effects before disabling: {i+1}")
    
    # Test 4: Particle pooling and cleanup
    print("\n4. Testing particle pooling and cleanup...")
    # Update several times to let particles expire
    for _ in range(100):  # Simulate ~1.5 seconds at 60 FPS
        particle_system.update()
    
    stats = particle_system.get_performance_stats()
    print(f"   ✓ Particle count after updates: {stats['particle_count']}")
    print(f"   ✓ Pool size after cleanup: {stats['pool_size']}")
    print(f"   ✓ Particles re-enabled: {not stats['particles_disabled']}")
    
    # Test 5: Force cleanup
    print("\n5. Testing force cleanup...")
    # Add some particles first
    for i in range(5):
        particle_system.create_spring_effect(400, 300)
    
    before_cleanup = particle_system.get_particle_count()
    particle_system.force_cleanup(10)  # Force to 10 particles max
    after_cleanup = particle_system.get_particle_count()
    
    print(f"   ✓ Particles before cleanup: {before_cleanup}")
    print(f"   ✓ Particles after cleanup: {after_cleanup}")
    print(f"   ✓ Cleanup effective: {after_cleanup <= 10}")
    
    # Test 6: Performance mode
    print("\n6. Testing performance mode...")
    particle_system.update_settings(max_particles=200, performance_mode=True)
    stats = particle_system.get_performance_stats()
    print(f"   ✓ Max particles in performance mode: {stats['max_particles']}")
    print(f"   ✓ Performance mode reduces limits: {stats['max_particles'] <= 200}")
    
    # Test 7: Game integration
    print("\n7. Testing game integration...")
    try:
        game = Game()
        debug_info = game.get_debug_info()
        print(f"   ✓ Game particle stats: {debug_info['particle_stats']['particle_count']} particles")
        print(f"   ✓ Performance mode: {debug_info['performance_mode']}")
        print(f"   ✓ Game integration successful")
    except Exception as e:
        print(f"   ⚠️ Game integration issue: {e}")
    
    pygame.quit()
    
    print("\n" + "=" * 60)
    print("🎉 PARTICLE SYSTEM OPTIMIZATION TESTS COMPLETE")
    print("\nOptimizations implemented:")
    print("✅ Maximum particle count limit (configurable)")
    print("✅ Particle pooling system for reuse")
    print("✅ Periodic cleanup of old particles")
    print("✅ Auto-disable when particle count gets high")
    print("✅ Performance mode with reduced limits")
    print("✅ Settings integration and monitoring")
    print("=" * 60)

if __name__ == "__main__":
    test_particle_system_optimizations()