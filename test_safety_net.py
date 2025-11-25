#!/usr/bin/env python3
"""
Test the safety net to prevent doodler from falling out of bounds
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_safety_net():
    """Test that safety net creates platforms when doodler is about to fall"""
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Initialize game objects
    game.init_game_objects()
    
    # Clear all platforms first to test safety net
    game.platforms.empty()
    game.all_sprites = pygame.sprite.LayeredUpdates()
    game.all_sprites.add(game.doodler)
    
    # Position doodler near screen bottom (danger zone)
    game.doodler.rect.y = SCREEN_HEIGHT - 20
    game.doodler.rect.x = SCREEN_WIDTH // 2
    game.doodler.velocity_y = 5  # Falling
    
    print(f"Initial state:")
    print(f"  Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"  Platform count: {len(game.platforms)}")
    print(f"  Danger zone: y > {SCREEN_HEIGHT - 50}")
    
    # Run game loop for several frames to trigger safety net
    frame_count = 0
    max_frames = 60
    safety_platforms_created = False
    
    while frame_count < max_frames:
        # Update game state
        game.handle_events()
        game.all_sprites.update()
        game.check_game_over()  # This will trigger the safety net
        
        frame_count += 1
        
        # Check if safety net activated (platforms created when doodler in danger)
        if game.doodler.rect.y > SCREEN_HEIGHT - 50 and len(game.platforms) > 0:
            safety_platforms_created = True
            print(f"Frame {frame_count}: Safety net activated!")
            print(f"  Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            print(f"  Platform count: {len(game.platforms)}")
            
            # Check if any platforms are near doodler
            nearby_platforms = []
            for platform in game.platforms:
                distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                if distance <= 100 and vertical_distance <= 200:
                    nearby_platforms.append(platform)
            
            print(f"  Nearby platforms: {len(nearby_platforms)}")
            for i, platform in enumerate(nearby_platforms[:3]):
                print(f"    Platform {i+1}: ({platform.rect.x}, {platform.rect.y})")
            
            break
        
        # Check for game over
        if game.doodler.rect.y > SCREEN_HEIGHT + 100:
            print(f"Frame {frame_count}: Game over - doodler fell too far")
            break
    
    if safety_platforms_created:
        print("\n✅ Safety net test PASSED - platforms created when doodler in danger")
    else:
        print(f"\n❌ Safety net test FAILED - no platforms created in {max_frames} frames")
        print(f"Final doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"Final platform count: {len(game.platforms)}")
    
    pygame.quit()
    return safety_platforms_created

if __name__ == "__main__":
    print("Testing safety net for doodler falling prevention...")
    result = test_safety_net()
    sys.exit(0 if result else 1)