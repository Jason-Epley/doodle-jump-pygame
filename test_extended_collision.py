#!/usr/bin/env python3
"""
Extended gameplay test for collision issues during realistic play.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_extended_collision():
    """Test collision during extended realistic gameplay"""
    print("🎮 EXTENDED COLLISION TEST")
    print("=" * 25)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Starting simulation...")
        print(f"Initial: Platforms={len(game.platforms)}")
        
        collision_failures = 0
        bounce_count = 0
        
        # Simulate 60 seconds of gameplay (3600 frames)
        for frame in range(3600):
            old_y = game.doodler.rect.y
            old_vel = game.doodler.vel_y
            
            # Update game normally
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            game.optimize_platforms()
            
            # Check if doodler bounced (collision worked)
            if old_vel > 0 and game.doodler.vel_y < 0:
                bounce_count += 1
            
            # Check if doodler is falling through everything
            if game.doodler.rect.y > game.camera_y + 800:
                # Look for platforms below doodler that should have been hit
                missed_platforms = []
                for platform in game.platforms:
                    if (abs(platform.rect.centerx - game.doodler.rect.centerx) < 50 and
                        platform.rect.y < game.doodler.rect.y and
                        platform.rect.y > game.doodler.rect.y - 200):
                        missed_platforms.append(platform)
                
                if missed_platforms:
                    collision_failures += 1
                    print(f"⚠️  Frame {frame}: Possible collision miss!")
                    print(f"   Doodler: Y={game.doodler.rect.y} vel={game.doodler.vel_y}")
                    print(f"   Camera: {game.camera_y}")
                    print(f"   Missed platforms: {len(missed_platforms)}")
                    if collision_failures >= 5:
                        print(f"💀 Too many collision failures, stopping test")
                        break
            
            # Log every 10 seconds
            if frame % 600 == 0:
                seconds = frame // 60
                print(f"{seconds:2d}s: Y={game.doodler.rect.y:4d}, Platforms={len(game.platforms):3d}, Bounces={bounce_count:3d}")
                
            # Check for game over
            if game.game_over:
                print(f"💀 Game over at {frame//60}s")
                break
        
        print(f"\n📊 Results:")
        print(f"   Duration: {frame//60:.0f} seconds") 
        print(f"   Bounces: {bounce_count}")
        print(f"   Collision failures: {collision_failures}")
        print(f"   Game over: {game.game_over}")
        
        return collision_failures == 0 and bounce_count > 10
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_extended_collision()
    print(f"\n{'✅ Collision system stable' if success else '❌ Collision issues detected'}")