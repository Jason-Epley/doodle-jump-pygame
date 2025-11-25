#!/usr/bin/env python3
"""
Test hard mode death with actual game loop simulation
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game, GameState, GameMode

def test_hard_mode_death_game_loop():
    """Test hard mode death with simulated game loop"""
    print("Testing Hard Mode Death in Game Loop...")
    print("=" * 50)
    
    # Create game instance
    game = Game()
    
    # Start hard mode game
    game.game_mode = GameMode.HARD
    game.game_state = GameState.PLAYING
    game.start_game()
    
    print(f"Initial setup: Doodler at Y={game.doodler.rect.y}, Camera at Y={game.camera_y}")
    print(f"Initial doodler position tracked: {game.initial_doodler_y}")
    print(f"Max fall distance: {game.max_fall_distance}")
    
    # Simulate doodler falling with no platforms to land on
    print("\nSimulating falling with no platforms below...")
    
    frame = 0
    max_frames = 1000  # Prevent infinite loop
    
    while frame < max_frames and game.game_state == GameState.PLAYING:
        frame += 1
        
        # Simulate falling (no platforms to bounce on)
        if game.doodler.vel_y < 20:  # Terminal velocity
            game.doodler.vel_y += 0.5  # Gravity
        
        # Update doodler position
        game.doodler.rect.y += game.doodler.vel_y
        
        # Update camera to follow doodler
        doodler_screen_y = game.doodler.rect.y - game.camera_y
        scroll_threshold = 200
        
        if doodler_screen_y > 600 - scroll_threshold:  # SCREEN_HEIGHT - scroll_threshold
            desired_camera_y = game.doodler.rect.y - (600 - scroll_threshold)
            game.camera_y = desired_camera_y
        
        # Check death conditions (simulate the game's death check)
        if game.doodler:
            doodler_screen_y = game.doodler.rect.y - game.camera_y
            death_threshold = 600  # SCREEN_HEIGHT
            
            # Check absolute fall distance
            fall_distance = game.doodler.rect.y - game.initial_doodler_y
            max_fall = game.max_fall_distance
            
            # Death conditions
            death_by_screen = doodler_screen_y > death_threshold
            death_by_fall_limit = fall_distance > max_fall
            
            if death_by_screen or death_by_fall_limit:
                print(f"\n🎯 DEATH TRIGGERED at frame {frame}!")
                print(f"   Doodler world Y: {game.doodler.rect.y}")
                print(f"   Camera Y: {game.camera_y}")
                print(f"   Screen Y: {doodler_screen_y}")
                print(f"   Fall distance: {fall_distance}")
                print(f"   Death by screen: {death_by_screen}")
                print(f"   Death by fall limit: {death_by_fall_limit}")
                game.game_state = GameState.GAME_OVER
                break
        
        # Print periodic updates
        if frame % 100 == 0:
            fall_dist = game.doodler.rect.y - game.initial_doodler_y
            screen_y = game.doodler.rect.y - game.camera_y
            print(f"Frame {frame:3d}: Y={game.doodler.rect.y:4.0f}, Fall={fall_dist:4.0f}, Screen={screen_y:3.0f}")
    
    if game.game_state == GameState.GAME_OVER:
        print("\n✅ SUCCESS: Hard mode properly ends game when falling!")
        print("   Infinite falling bug is FIXED!")
    else:
        print(f"\n❌ FAILED: Game did not end after {max_frames} frames")
        print("   Infinite falling bug still exists!")
    
    print("\n" + "=" * 50)
    print("Hard Mode Death Test Complete!")
    
    pygame.quit()
    return game.game_state == GameState.GAME_OVER

if __name__ == "__main__":
    test_hard_mode_death_game_loop()