#!/usr/bin/env python3
"""
Test platform visibility during gameplay simulation
"""
import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gameplay_platform_visibility():
    """Simulate gameplay and check if platforms remain visible"""
    print("Testing platform visibility during gameplay...")
    
    try:
        pygame.init()
        
        from doodle_jump import Game, GameMode, GameState, SCREEN_HEIGHT, SCREEN_WIDTH
        
        game = Game()
        game.game_mode = GameMode.NORMAL
        game.game_state = GameState.PLAYING
        
        print("Initializing game...")
        game.init_game_objects()
        
        print(f"Initial state:")
        print(f"  Camera Y: {game.camera_y}")
        print(f"  Target Camera Y: {game.target_camera_y}")
        print(f"  Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"  Platforms: {len(game.platforms)}")
        
        # Update visible platforms
        game.update_visible_platforms()
        visible_count = len(game.visible_platforms)
        print(f"  Visible platforms: {visible_count}")
        
        # Simulate a few game updates
        print("\nSimulating gameplay updates...")
        for i in range(5):
            print(f"\nUpdate {i+1}:")
            
            # Update doodler (simulate some upward movement)
            if hasattr(game.doodler, 'update'):
                # Simulate jumping
                if i == 0:
                    game.doodler.vel_y = -15  # Simulate jump
                    
                game.doodler.update()
                
            # Update camera
            game.update_camera()
            
            # Update visible platforms
            game.update_visible_platforms()
            
            print(f"  Camera Y: {game.camera_y:.1f}")
            print(f"  Doodler Y: {game.doodler.rect.y}")
            print(f"  Visible platforms: {len(game.visible_platforms)}")
            
            # Check if any platforms are in screen coordinates
            screen_platforms = []
            for platform in game.visible_platforms:
                screen_y = platform.rect.y - game.camera_y
                if 0 <= screen_y <= SCREEN_HEIGHT:
                    screen_platforms.append((platform.rect.x, screen_y))
            
            print(f"  Platforms on screen: {len(screen_platforms)}")
            if screen_platforms and len(screen_platforms) <= 5:  # Show a few examples
                for x, y in screen_platforms:
                    print(f"    Platform at screen coords ({x}, {y:.1f})")
                    
        # Final check - are there platforms near the starting area?
        starting_area_platforms = 0
        for platform in game.platforms:
            screen_y = platform.rect.y - game.camera_y
            if SCREEN_HEIGHT - 200 <= screen_y <= SCREEN_HEIGHT:  # Bottom 200 pixels
                starting_area_platforms += 1
        
        print(f"\nFinal assessment:")
        print(f"  Platforms in starting area (bottom 200px): {starting_area_platforms}")
        print(f"  Total visible platforms: {len(game.visible_platforms)}")
        
        pygame.quit()
        
        success = len(game.visible_platforms) > 0 and starting_area_platforms > 0
        
        print("\n" + "="*60)
        if success:
            print("PLATFORM VISIBILITY TEST: SUCCESS")
            print("✓ Platforms are visible during gameplay")
            print("✓ Starting area has platforms")
        else:
            print("PLATFORM VISIBILITY TEST: FAILED")
            if len(game.visible_platforms) == 0:
                print("❌ No platforms visible!")
            if starting_area_platforms == 0:
                print("❌ No platforms in starting area!")
        print("="*60)
        
        return success
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        return False

if __name__ == "__main__":
    success = test_gameplay_platform_visibility()
    
    if success:
        print("\n🎮 Platforms should now be visible during gameplay!")
        print("The coordinate system has been fixed.")
    else:
        print("\n⚠️ Platform visibility issues remain")