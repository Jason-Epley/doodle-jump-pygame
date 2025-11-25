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
            old_camera = game.camera_y
            old_platform_count = len(game.platforms)
            
            # Update game
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            game.optimize_platforms()
            
            # Check every 60 frames (1 second)
            if frame % 60 == 0:
                platform_ys = [p.rect.y for p in game.platforms] if game.platforms else []
                if platform_ys:
                    min_y, max_y = min(platform_ys), max(platform_ys)
                    
                    # Check if there are platforms above doodler
                    platforms_above = sum(1 for y in platform_ys if y < game.doodler.rect.y)
                    platforms_below = sum(1 for y in platform_ys if y > game.doodler.rect.y)
                    
                    # Check reachable platforms (within ~140 pixels above)
                    reachable_platforms = sum(1 for y in platform_ys 
                                            if y < game.doodler.rect.y and 
                                               (game.doodler.rect.y - y) <= 140)
                    
                    print(f"{frame//60:2d}s: Doodler Y={game.doodler.rect.y:5d}, Camera={game.camera_y:6.0f}, "
                          f"Platforms={len(game.platforms):3d}, Above={platforms_above:2d}, "
                          f"Below={platforms_below:2d}, Reachable={reachable_platforms:2d}")
                    
                    if reachable_platforms == 0:
                        print(f"    ⚠️  NO REACHABLE PLATFORMS!")
                        # Show closest platforms above
                        platforms_above_y = [y for y in platform_ys if y < game.doodler.rect.y]
                        if platforms_above_y:
                            closest_above = min(platforms_above_y, key=lambda y: game.doodler.rect.y - y)
                            distance = game.doodler.rect.y - closest_above
                            print(f"    Closest platform above: {distance:.0f} pixels away")
                else:
                    print(f"{frame//60:2d}s: Doodler Y={game.doodler.rect.y:5d}, Camera={game.camera_y:6.0f}, "
                          f"NO PLATFORMS!")
            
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
        
        if hasattr(game, 'doodler') and game.doodler:
            print(f"Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            print(f"Doodler center: ({game.doodler.rect.centerx}, {game.doodler.rect.centery})")
        
        platform_count = len(game.platforms)
        print(f"Total platforms created: {platform_count}")
        
        visible_platforms = 0
        if platform_count > 0:
            print("\nPlatform positions:")
            for i, platform in enumerate(game.platforms):
                y_pos = platform.rect.y
                x_pos = platform.rect.x
                visible = 0 <= y_pos <= SCREEN_HEIGHT
                if visible:
                    visible_platforms += 1
                    
                print(f"Platform {i+1}: ({x_pos}, {y_pos}) - {'VISIBLE' if visible else 'OFF-SCREEN'}")
                
                if i >= 10:  # Limit output for readability
                    remaining = platform_count - 11
                    if remaining > 0:
                        print(f"... and {remaining} more platforms")
                    break
        
        print(f"\nVisible platforms (0-{SCREEN_HEIGHT}): {visible_platforms}/{platform_count}")
        
        # Check if starting platform exists near doodler
        starting_platform_found = False
        if hasattr(game, 'doodler') and game.doodler:
            doodler_y = game.doodler.rect.y
            for platform in game.platforms:
                platform_distance = abs(platform.rect.y - doodler_y)
                if platform_distance < 100:  # Within reasonable jumping distance
                    starting_platform_found = True
                    print(f"Starting platform found at distance {platform_distance} pixels")
                    break
        
        pygame.quit()
        
        success = visible_platforms > 0 and starting_platform_found
        
        print("\n" + "="*60)
        if success:
            print("PLATFORM POSITIONING TEST: SUCCESS")
            print("✓ Platforms are visible on screen")
            print("✓ Starting platform near doodler")
        else:
            print("PLATFORM POSITIONING TEST: FAILED")
            if visible_platforms == 0:
                print("❌ No platforms visible on screen!")
            if not starting_platform_found:
                print("❌ No starting platform near doodler!")
        print("="*60)
        
        return success
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        return False

if __name__ == "__main__":
    success = test_platform_positioning()
    
    if not success:
        print("\n🔧 Platform positioning needs to be fixed!")
    else:
        print("\n✅ Platform positioning looks correct!")