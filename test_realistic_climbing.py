#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def test_realistic_climbing():
    """Test camera tracking during realistic doodler climbing"""
    print("Testing realistic doodler climbing...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.NORMAL
    game.start_game()
    
    print(f"Starting state:")
    print(f"  Doodler world Y: {game.doodler.rect.y}")
    print(f"  Camera Y: {game.camera_y}")
    
    # Simulate multiple small jumps upward (like normal gameplay)
    for jump in range(10):
        # Simulate a jump (negative velocity = upward movement)
        game.doodler.vel_y = -15  # Typical jump power
        
        # Simulate several physics updates for this jump
        for frame in range(20):  # About 20 frames per jump arc
            # Update doodler physics (movement)
            old_y = game.doodler.rect.y
            game.doodler.update()
            
            # Update camera
            game.update_camera()
            
            # Check screen position
            screen_y = game.doodler.rect.y - game.camera_y
            
            # Only print every 4th frame to reduce output
            if frame % 4 == 0:
                print(f"Jump {jump+1}, Frame {frame}: world_y={game.doodler.rect.y}, camera_y={game.camera_y:.1f}, screen_y={screen_y:.1f}")
            
            # Stop if doodler has hit the ground or gone too high
            if game.doodler.rect.y > SCREEN_HEIGHT:
                break
        
        # Brief pause between jumps
        print()
    
    pygame.quit()

if __name__ == "__main__":
    test_realistic_climbing()