#!/usr/bin/env python3
"""
Test platform positioning during gameplay.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_platform_positions():
    """Test platform positions during gameplay simulation"""
    print("🔍 PLATFORM POSITIONING TEST")
    print("=" * 30)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Initial state:")
        print(f"  Doodler: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"  Camera: {game.camera_y}")
        print(f"  Platforms: {len(game.platforms)}")
        
        # Get platform positions
        if game.platforms:
            platform_ys = [p.rect.y for p in game.platforms]
            print(f"  Platform Y range: {min(platform_ys)} to {max(platform_ys)}")
        
        # Simulate 10 seconds of gameplay
        for frame in range(600):
            # Update game
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            game.optimize_platforms()
            
            # Check every 60 frames (1 second)
            if frame % 60 == 0:
                platform_ys = [p.rect.y for p in game.platforms] if game.platforms else []
                if platform_ys:
                    # Check reachable platforms (within ~140 pixels above)
                    reachable_platforms = sum(1 for y in platform_ys 
                                            if y < game.doodler.rect.y and 
                                               (game.doodler.rect.y - y) <= 140)
                    
                    print(f"{frame//60:2d}s: Doodler Y={game.doodler.rect.y:5d}, Camera={game.camera_y:6.0f}, "
                          f"Platforms={len(game.platforms):3d}, Reachable={reachable_platforms:2d}")
                    
                    if reachable_platforms == 0:
                        print(f"    ⚠️  NO REACHABLE PLATFORMS!")
                else:
                    print(f"{frame//60:2d}s: NO PLATFORMS!")
            
            # Stop if game over
            if game.game_over:
                print(f"Game over at {frame//60:.1f} seconds")
                break
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_platform_positions()
    print(f"\n✅ Test complete")