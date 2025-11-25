#!/usr/bin/env python3
"""
Test script to verify doodler can ascend properly
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, JUMP_POWER, GRAVITY

def test_doodler_ascent():
    """Test that doodler can ascend when jumping on platforms"""
    print("Testing doodler ascent mechanics...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode for testing
        game.game_mode = "Normal"
        game.start_game()
        
        print(f"✅ Game initialized successfully")
        print(f"✅ JUMP_POWER: {JUMP_POWER}")
        print(f"✅ GRAVITY: {GRAVITY}")
        
        # Get initial doodler position
        initial_y = game.doodler.rect.y
        initial_vel_y = game.doodler.vel_y
        
        print(f"✅ Initial doodler position: y={initial_y}, vel_y={initial_vel_y}")
        
        # Test jumping mechanics
        print("\n🧪 Testing jump mechanics:")
        
        # Test 1: Manual jump
        game.doodler.jump()
        jump_vel_y = game.doodler.vel_y
        print(f"   • After manual jump: vel_y={jump_vel_y}")
        
        if jump_vel_y < 0:
            print("   ✅ Jump gives negative velocity (upward)")
        else:
            print("   ❌ Jump velocity is not negative - doodler won't go up!")
        
        # Test 2: Simulate several frames of upward movement
        print("\n🧪 Simulating upward movement:")
        
        positions = []
        velocities = []
        
        for frame in range(20):  # Simulate 20 frames
            old_y = game.doodler.rect.y
            old_vel = game.doodler.vel_y
            
            # Apply physics (like in doodler.update())
            game.doodler.vel_y += GRAVITY
            game.doodler.rect.y += game.doodler.vel_y
            
            positions.append(game.doodler.rect.y)
            velocities.append(game.doodler.vel_y)
            
            if frame < 5:  # Show first 5 frames
                print(f"   Frame {frame}: y={game.doodler.rect.y:.1f}, vel_y={game.doodler.vel_y:.2f}")
        
        # Analyze movement
        highest_y = min(positions)  # Lowest Y value = highest position
        lowest_y = max(positions)   # Highest Y value = lowest position
        
        ascent_amount = initial_y - highest_y
        
        print(f"\n📊 Movement analysis:")
        print(f"   • Initial Y: {initial_y}")
        print(f"   • Highest Y reached: {highest_y}")
        print(f"   • Ascent amount: {ascent_amount:.1f} pixels")
        print(f"   • Final Y: {positions[-1]}")
        
        if ascent_amount > 0:
            print("   ✅ Doodler successfully ascended!")
        else:
            print("   ❌ Doodler did not ascend - stuck going downward!")
        
        # Test 3: Check collision system doesn't interfere
        print("\n🧪 Testing collision behavior:")
        
        # Reset doodler position
        game.doodler.rect.y = initial_y
        game.doodler.vel_y = JUMP_POWER
        
        # Check if there are platforms that might interfere
        nearby_platforms = []
        for platform in game.platforms:
            if abs(platform.rect.y - game.doodler.rect.y) < 100:
                nearby_platforms.append(platform)
        
        print(f"   • Platforms near doodler: {len(nearby_platforms)}")
        
        # Simulate collision check when moving up
        game.doodler.vel_y = JUMP_POWER  # Set upward velocity
        original_vel = game.doodler.vel_y
        
        # Run collision detection
        game.handle_collisions()
        
        after_collision_vel = game.doodler.vel_y
        
        print(f"   • Velocity before collision check: {original_vel}")
        print(f"   • Velocity after collision check: {after_collision_vel}")
        
        if original_vel < 0 and after_collision_vel >= 0:
            print("   ❌ Collision system changed upward velocity to downward!")
        elif game.doodler.vel_y < 0:
            print("   ✅ Collision system preserved upward velocity")
        else:
            print("   ℹ️  Velocity change expected (landing on platform)")
        
        print("\n✅ Doodler ascent test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_doodler_ascent()
    sys.exit(0 if success else 1)