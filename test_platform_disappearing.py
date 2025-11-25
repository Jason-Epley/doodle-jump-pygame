#!/usr/bin/env python3
"""
Test for platform disappearing after first jump
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_platform_disappearing():
    """Test what happens to platforms after first jump"""
    print("🔍 PLATFORM DISAPPEARING TEST")
    print("=" * 30)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Initial setup:")
        print(f"  Platforms: {len(game.platforms)}")
        print(f"  Doodler: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        
        # Find starting platform
        starting_platform = None
        for platform in game.platforms:
            if abs(platform.rect.y - 550) < 50:  # Near starting position
                starting_platform = platform
                break
        
        if starting_platform:
            print(f"  Starting platform: ({starting_platform.rect.x}, {starting_platform.rect.y})")
            
        # Track platform IDs before jump
        initial_platform_ids = set(id(p) for p in game.platforms)
        initial_platform_positions = [(p.rect.x, p.rect.y, id(p)) for p in game.platforms]
        
        print(f"\nSimulating first jump...")
        
        bounce_occurred = False
        platform_count_log = []
        
        # Run simulation until first bounce + a bit more
        for frame in range(200):
            old_vel = game.doodler.vel_y
            old_platform_count = len(game.platforms)
            
            # Update game
            game.doodler.update()
            game.handle_collisions() 
            game.update_camera()
            game.optimize_platforms()
            
            # Log platform count changes
            if len(game.platforms) != old_platform_count:
                platform_count_log.append((frame, old_platform_count, len(game.platforms)))
            
            # Detect first bounce
            if old_vel > 0 and game.doodler.vel_y < 0 and not bounce_occurred:
                bounce_occurred = True
                print(f"  First bounce at frame {frame}!")
                print(f"  Platform count: {len(game.platforms)}")
                
                # Check which platforms still exist
                current_platform_ids = set(id(p) for p in game.platforms)
                disappeared_ids = initial_platform_ids - current_platform_ids
                
                print(f"  Platforms disappeared: {len(disappeared_ids)}")
                
                if starting_platform:
                    still_exists = starting_platform in game.platforms
                    print(f"  Starting platform still exists: {still_exists}")
                    
                # Show nearby platforms after bounce
                nearby_platforms = []
                for platform in game.platforms:
                    distance = abs(platform.rect.y - game.doodler.rect.y)
                    if distance <= 200:
                        nearby_platforms.append((platform.rect.x, platform.rect.y, distance))
                        
                print(f"  Nearby platforms after bounce: {len(nearby_platforms)}")
                for x, y, dist in nearby_platforms[:3]:  # Show first 3
                    print(f"    Platform at ({x}, {y}) distance: {dist:.0f}")
            
            # Log every 30 frames after bounce
            if bounce_occurred and frame % 30 == 0:
                reachable = sum(1 for p in game.platforms 
                               if abs(p.rect.y - game.doodler.rect.y) <= 150)
                print(f"  Frame {frame}: Platforms={len(game.platforms)}, Reachable={reachable}")
            
            # Check if doodler falls too far
            if game.doodler.rect.y > 1000:
                print(f"  Doodler fell to Y={game.doodler.rect.y} at frame {frame}")
                break
                
            if game.game_over:
                print(f"  Game over at frame {frame}")
                break
        
        print(f"\nPlatform count changes:")
        for frame, old_count, new_count in platform_count_log:
            change = "+" if new_count > old_count else "-"
            print(f"  Frame {frame}: {old_count} → {new_count} ({change}{abs(new_count-old_count)})")
        
        print(f"\nFinal state:")
        print(f"  Platforms: {len(game.platforms)}")
        print(f"  Doodler Y: {game.doodler.rect.y}")
        print(f"  Game over: {game.game_over}")
        
        return not game.game_over
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_platform_disappearing()
    print(f"\n{'✅ No platform disappearing detected' if success else '❌ Platform disappearing issue found'}")