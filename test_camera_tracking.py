#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def test_camera_tracking():
    """Test camera tracking when doodler moves up"""
    print("Testing camera tracking...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.NORMAL
    game.start_game()
    
    print(f"Initial state:")
    print(f"  Doodler world position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"  Camera Y: {game.camera_y}")
    print(f"  Target Camera Y: {game.target_camera_y}")
    
    # Calculate doodler's screen position
    doodler_screen_y = game.doodler.rect.y - game.camera_y
    print(f"  Doodler screen Y: {doodler_screen_y}")
    
    # Simulate doodler moving up significantly
    print(f"\nSimulating doodler climbing up...")
    
    # Move doodler up by 400 pixels (should definitely trigger camera)
    game.doodler.rect.y -= 400
    
    print(f"After moving doodler up 400 pixels:")
    print(f"  Doodler world position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    
    # Update camera
    game.update_camera()
    
    print(f"  Camera Y after update: {game.camera_y}")
    print(f"  Target Camera Y after update: {game.target_camera_y}")
    
    # Calculate new screen position
    doodler_screen_y = game.doodler.rect.y - game.camera_y
    print(f"  Doodler screen Y after camera update: {doodler_screen_y}")
    
    # Test a few more updates to see smooth scrolling
    print(f"\nTesting smooth scrolling over multiple frames:")
    for i in range(5):
        old_camera_y = game.camera_y
        game.update_camera()
        camera_change = game.camera_y - old_camera_y
        doodler_screen_y = game.doodler.rect.y - game.camera_y
        print(f"  Frame {i+1}: camera_y={game.camera_y:.1f} (change: {camera_change:.1f}), doodler_screen_y={doodler_screen_y:.1f}")
    
    pygame.quit()

if __name__ == "__main__":
    test_camera_tracking()