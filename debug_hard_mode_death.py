#!/usr/bin/env python3
"""
Debug script for hard mode death mechanics
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameState, GameMode

def debug_hard_mode_death():
    """Debug hard mode death mechanics"""
    print("Debugging Hard Mode Death Mechanics...")
    print("=" * 60)
    
    # Create game instance
    game = Game()
    
    # Start hard mode game
    game.game_mode = GameMode.HARD
    game.start_game()
    
    print("1. Initial Setup:")
    print(f"   Game mode: {game.game_mode}")
    print(f"   Camera Y: {game.camera_y}")
    print(f"   Doodler pos: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"   Immediate death setting: {game.settings.get('immediate_death', True)}")
    print(f"   Safety net setting: {game.settings.get('safety_net_enabled', False)}")
    
    # Calculate death threshold
    death_threshold = 600 if game.settings.get("immediate_death", True) else 700  # SCREEN_HEIGHT = 600
    print(f"   Death threshold: {death_threshold}px")
    
    print("\n2. Testing Death Mechanics:")
    
    # Simulate doodler falling very far down
    original_y = game.doodler.rect.y
    test_positions = [700, 800, 1000, 1500, 2000]
    
    for test_y in test_positions:
        # Move doodler to test position
        game.doodler.rect.y = test_y
        game.doodler.vel_y = 10  # Falling
        
        # Calculate screen position
        doodler_screen_y = game.doodler.rect.y - game.camera_y
        
        print(f"   Position Y={test_y}:")
        print(f"     Camera Y: {game.camera_y}")
        print(f"     Doodler screen Y: {doodler_screen_y}")
        print(f"     Should die: {doodler_screen_y > death_threshold}")
        
        # Test if game would end
        if doodler_screen_y > death_threshold:
            print(f"     ✅ Death condition met at screen Y {doodler_screen_y}")
        else:
            print(f"     ❌ Still alive at screen Y {doodler_screen_y}")
        print()
    
    # Restore original position
    game.doodler.rect.y = original_y
    
    print("3. Testing Camera Behavior:")
    
    # Test camera following when doodler falls
    for i in range(5):
        game.doodler.rect.y += 200  # Move down 200px each step
        old_camera = game.camera_y
        
        # Update camera (simulate the camera update logic)
        scroll_threshold = game.settings.get("scroll_threshold", 200)
        doodler_screen_y = game.doodler.rect.y - game.camera_y
        
        if doodler_screen_y > 600 - scroll_threshold:  # SCREEN_HEIGHT - scroll_threshold
            desired_camera_y = game.doodler.rect.y - (600 - scroll_threshold)
            game.target_camera_y = desired_camera_y
            game.camera_y = game.target_camera_y  # Instant for testing
        
        print(f"   Step {i+1}: Doodler Y={game.doodler.rect.y}, Camera Y={game.camera_y}")
        print(f"            Screen Y={doodler_screen_y}, Camera moved: {game.camera_y - old_camera}")
    
    print("\n4. Platform Generation Test:")
    print(f"   Current platforms: {len(game.platforms)}")
    
    # Check if platforms exist below doodler
    platforms_below = [p for p in game.platforms if p.rect.y > game.doodler.rect.y]
    print(f"   Platforms below doodler: {len(platforms_below)}")
    
    if platforms_below:
        closest_below = min(platforms_below, key=lambda p: p.rect.y - game.doodler.rect.y)
        distance = closest_below.rect.y - game.doodler.rect.y
        print(f"   Closest platform below: {distance}px away")
    else:
        print("   ❌ NO PLATFORMS BELOW DOODLER - This could cause infinite falling!")
    
    print("\n" + "=" * 60)
    print("🔍 Hard Mode Death Debug Complete")
    
    # Check for infinite falling scenario
    if len(platforms_below) == 0:
        print("⚠️  ISSUE DETECTED: No platforms below doodler in hard mode!")
        print("   This could cause infinite falling without death.")
        print("   Camera follows doodler down, so screen position never exceeds threshold.")
    
    pygame.quit()
    return True

if __name__ == "__main__":
    debug_hard_mode_death()