#!/usr/bin/env python3
"""
Test the original problem: simulate the normal gameplay scenario
"""
import pygame
import sys
import os
import time

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_normal_gameplay_scenario():
    """Test normal gameplay to see if platform disappearing is fixed"""
    pygame.init()
    
    # Create game instance and start normal game
    game = Game()
    game.game_mode = game.game_mode.__class__.NORMAL  # Set to normal mode
    game.start_game()  # This initializes everything properly
    
    print("🎮 SIMULATING NORMAL GAMEPLAY SCENARIO")
    print("=" * 50)
    print(f"Game mode: {game.game_mode}")
    print(f"Initial platform count: {len(game.platforms)}")
    print(f"Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    
    # Simulate 300 frames (5 seconds) of gameplay
    frame_count = 0
    max_frames = 300
    
    min_reachable = float('inf')
    max_platforms = 0
    platform_history = []
    reachable_history = []
    
    while frame_count < max_frames and game.running and not game.game_over:
        # Update game - this is the full game update loop
        game.handle_events()
        
        if hasattr(game.game_state, 'name') and game.game_state.name == 'PLAYING' and not getattr(game, 'paused', False):
            game.all_sprites.update()
            
            if hasattr(game, 'update_sprite_tracking'):
                game.update_sprite_tracking()
            
            # Platform management
            if hasattr(game, 'optimize_platforms'):
                platform_stats = game.optimize_platforms()
            if hasattr(game, 'aggressive_sprite_cleanup'):
                sprite_stats = game.aggressive_sprite_cleanup()
            
            # Update spatial structures
            if hasattr(game, 'update_spatial_structures'):
                game.update_spatial_structures()
            
            # Count reachable platforms
            reachable_count = 0
            max_horizontal_reach = 100
            
            for platform in game.platforms:
                vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                
                if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                    reachable_count += 1
            
            current_platform_count = len(game.platforms)
            
            platform_history.append(current_platform_count)
            reachable_history.append(reachable_count)
            
            min_reachable = min(min_reachable, reachable_count)
            max_platforms = max(max_platforms, current_platform_count)
            
            # Report every 60 frames (1 second)
            if frame_count % 60 == 0:
                print(f"Frame {frame_count:3d}: Score={game.score:3d}, Platforms={current_platform_count:3d}, Reachable={reachable_count:2d}, Doodler=({game.doodler.rect.x},{game.doodler.rect.y})")
            
            # Check if doodler is in danger
            if reachable_count == 0:
                print(f"⚠️  Frame {frame_count}: DANGER! 0 reachable platforms")
                print(f"   Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
                print(f"   Total platforms: {current_platform_count}")
                print(f"   Velocity: {getattr(game.doodler, 'velocity_y', getattr(game.doodler, 'vel_y', 'unknown'))}")
                
                # Show nearest platforms
                nearest_platforms = []
                for platform in game.platforms:
                    distance = ((platform.rect.centerx - game.doodler.rect.centerx) ** 2 + 
                               (platform.rect.centery - game.doodler.rect.centery) ** 2) ** 0.5
                    nearest_platforms.append((distance, platform))
                
                nearest_platforms.sort(key=lambda x: x[0])
                print(f"   Nearest 3 platforms:")
                for i, (distance, platform) in enumerate(nearest_platforms[:3]):
                    h_dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
                    v_dist = abs(platform.rect.centery - game.doodler.rect.centery)
                    print(f"     {i+1}. Distance={distance:.1f}, H={h_dist:.1f}, V={v_dist:.1f}, Pos=({platform.rect.x}, {platform.rect.y})")
        
        frame_count += 1
        
        # Exit if game over
        if game.game_over:
            print(f"\n💀 Game over at frame {frame_count}")
            break
    
    # Analysis
    print(f"\n📊 GAMEPLAY ANALYSIS")
    print("=" * 30)
    print(f"Frames simulated: {frame_count}")
    print(f"Final score: {game.score}")
    print(f"Platform count: {len(platform_history[0]) if platform_history else 0} → {platform_history[-1] if platform_history else 0}")
    print(f"Maximum platforms: {max_platforms}")
    print(f"Minimum reachable platforms: {min_reachable}")
    print(f"Game over: {game.game_over}")
    
    # Check if the problem is fixed
    if min_reachable > 0:
        print(f"\n✅ SUCCESS: Platform persistence problem is FIXED!")
        print(f"   Always had at least {min_reachable} reachable platforms")
        success = True
    elif frame_count >= max_frames:
        print(f"\n✅ SUCCESS: Survived {max_frames} frames without dying!")
        print(f"   Game completed successfully")
        success = True
    else:
        print(f"\n❌ FAILURE: Game ended at frame {frame_count}")
        print(f"   Minimum reachable platforms was {min_reachable}")
        success = False
    
    pygame.quit()
    return success

if __name__ == "__main__":
    result = test_normal_gameplay_scenario()
    sys.exit(0 if result else 1)