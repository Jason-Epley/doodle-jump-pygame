#!/usr/bin/env python3

import pygame
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameState, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

def test_complete_game_flow():
    """Test complete game flow from menu to gameplay"""
    print("Testing complete game flow...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    
    print(f"1. Game initialized in state: {game.game_state}")
    
    # Switch to Normal Mode and start
    print("2. Starting Normal Mode...")
    game.game_mode = GameMode.NORMAL  # Set normal mode
    game.start_game()  # Start the game
    
    print(f"3. Game state after start: {game.game_state}")
    print(f"   Camera Y: {game.camera_y}")
    print(f"   Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"   Total platforms: {len(game.platforms)}")
    
    # Update visible platforms
    game.update_visible_platforms()
    print(f"   Visible platforms: {len(game.visible_platforms)}")
    
    # Check platforms in starting area (where doodler starts)
    doodler_area_platforms = 0
    for platform in game.platforms:
        screen_y = platform.rect.y - game.camera_y
        # Check area around doodler (±100 pixels vertically)
        if game.doodler.rect.y - 100 <= platform.rect.y <= game.doodler.rect.y + 100:
            doodler_area_platforms += 1
            print(f"   Platform near doodler: world_y={platform.rect.y}, screen_y={screen_y}")
    
    print(f"   Platforms near doodler: {doodler_area_platforms}")
    
    # Simulate a few game updates
    print("4. Simulating game updates...")
    
    for i in range(3):
        # Update game physics
        if game.doodler:
            game.doodler.update()
        
        # Update camera
        game.update_camera()
        
        # Update visible platforms
        game.update_visible_platforms()
        
        print(f"   Update {i+1}: camera_y={game.camera_y:.1f}, doodler_y={game.doodler.rect.y}, visible={len(game.visible_platforms)}")
        
        # Check if any platforms are visible on screen
        on_screen_platforms = 0
        for platform in game.visible_platforms:
            screen_y = platform.rect.y - game.camera_y
            if 0 <= screen_y <= SCREEN_HEIGHT:
                on_screen_platforms += 1
        print(f"              platforms_on_screen={on_screen_platforms}")
    
    pygame.quit()
    
    return doodler_area_platforms > 0

if __name__ == "__main__":
    success = test_complete_game_flow()
    
    print("\n" + "="*60)
    if success:
        print("GAME FLOW TEST: PASSED")
        print("✓ Platforms found near doodler starting position")
    else:
        print("GAME FLOW TEST: FAILED")
        print("❌ No platforms found near doodler!")
    print("="*60)