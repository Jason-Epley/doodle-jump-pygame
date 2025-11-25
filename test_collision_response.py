#!/usr/bin/env python3
"""
Test collision response to verify jumping behavior
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_collision_response():
    """Test collision detection and jump response"""
    pygame.init()
    
    # Create game instance and start normal game
    game = Game()
    game.game_mode = game.game_mode.__class__.NORMAL
    game.start_game()
    
    print("🎮 TESTING COLLISION RESPONSE")
    print("=" * 50)
    
    # Manually place doodler on a platform to test jumping
    if len(game.platforms) > 0:
        first_platform = list(game.platforms)[0]
        print(f"First platform at: ({first_platform.rect.x}, {first_platform.rect.y})")
        
        # Position doodler to overlap with the platform (simulating landing)
        game.doodler.rect.centerx = first_platform.rect.centerx
        game.doodler.rect.bottom = first_platform.rect.top + 5  # Slightly overlapping
        game.doodler.vel_y = 5.0  # Falling velocity to trigger collision
        
        print(f"Positioned doodler at: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"Doodler velocity: {game.doodler.vel_y}")
        print(f"Platform rect: {first_platform.rect}")
        print(f"Doodler rect: {game.doodler.rect}")
        
        # Test collision detection methods directly
        print(f"\n🔍 TESTING COLLISION DETECTION METHODS:")
        
        # Test optimized collision detection
        collision_platform = game.optimized_collision_detection()
        print(f"optimized_collision_detection() result: {collision_platform}")
        
        # Test manual collision check
        manual_collision = pygame.sprite.spritecollide(game.doodler, game.platforms, False)
        print(f"pygame.sprite.spritecollide() result: {len(manual_collision)} platforms")
        if manual_collision:
            print(f"  Colliding platform: {manual_collision[0].rect}")
        
        # Test the collision conditions manually
        if collision_platform:
            platform = collision_platform
            condition1 = game.doodler.rect.bottom <= platform.rect.top + 20
            condition2 = game.doodler.rect.centerx >= platform.rect.left
            condition3 = game.doodler.rect.centerx <= platform.rect.right
            
            print(f"\n🧮 COLLISION CONDITIONS:")
            print(f"  Doodler bottom ({game.doodler.rect.bottom}) <= Platform top + 20 ({platform.rect.top + 20}): {condition1}")
            print(f"  Doodler centerx ({game.doodler.rect.centerx}) >= Platform left ({platform.rect.left}): {condition2}")
            print(f"  Doodler centerx ({game.doodler.rect.centerx}) <= Platform right ({platform.rect.right}): {condition3}")
            print(f"  All conditions met: {condition1 and condition2 and condition3}")
        
        # Now test actual collision handling
        print(f"\n🏀 TESTING COLLISION HANDLING:")
        initial_velocity = game.doodler.vel_y
        print(f"Initial velocity: {initial_velocity}")
        
        # Call handle_collisions manually
        game.handle_collisions()
        
        final_velocity = game.doodler.vel_y
        print(f"Final velocity: {final_velocity}")
        print(f"Velocity changed: {initial_velocity != final_velocity}")
        
        if final_velocity < 0:
            print(f"✅ SUCCESS: Doodler jumped! Velocity became negative ({final_velocity})")
            return True
        else:
            print(f"❌ FAILURE: Doodler didn't jump. Velocity remained {final_velocity}")
            return False
    else:
        print("❌ No platforms available for testing")
        return False
    
    pygame.quit()

if __name__ == "__main__":
    print("Testing collision response...")
    result = test_collision_response()
    sys.exit(0 if result else 1)