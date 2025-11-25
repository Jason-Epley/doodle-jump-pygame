#!/usr/bin/env python3
"""
Debug script to investigate platform disappearing issue.
Tests platform visibility, collision detection, and game state in real-time.
"""

import pygame
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the game
from doodle_jump import Game

def debug_platform_issue():
    """Debug platform visibility and collision issues"""
    print("🔍 DEBUGGING PLATFORM DISAPPEARING ISSUE")
    print("=" * 50)
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Initialize the game (creates doodler and platforms)
    game.start_game()
    
    print(f"Initial setup:")
    print(f"  Doodler position: {game.doodler.rect.center}")
    print(f"  Platform count: {len(game.platforms)}")
    print(f"  Camera Y: {game.camera_y}")
    print()
    
    # Run for a short time and monitor
    frames_run = 0
    max_frames = 300  # 5 seconds
    
    # Game loop
    while frames_run < max_frames and not game.game_over:
        # Handle minimal events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                break
        
        # Store previous state
        prev_platform_count = len(game.platforms)
        prev_pos = game.doodler.rect.center
        prev_vel = game.doodler.vel_y
        prev_camera = game.camera_y
        
        # Update game state
        game.all_sprites.update()
        game.handle_collisions()
        game.optimize_platforms()
        game.update_camera()
        game.check_game_over()
        
        # Check for significant changes
        new_platform_count = len(game.platforms)
        new_pos = game.doodler.rect.center
        new_vel = game.doodler.vel_y
        new_camera = game.camera_y
        
        # Report every 60 frames (1 second)
        if frames_run % 60 == 0 and frames_run > 0:
            seconds = frames_run // 60
            print(f"Second {seconds}:")
            print(f"  Doodler: pos={new_pos}, vel={new_vel:.1f}")
            print(f"  Platforms: count={new_platform_count}, camera_y={new_camera:.1f}")
            
            # Check platforms near doodler
            nearby_platforms = []
            for platform in game.platforms:
                distance = abs(platform.rect.centery - new_pos[1])
                if distance < 200:  # Within 200 pixels
                    nearby_platforms.append((platform.rect.center, distance))
            
            nearby_platforms.sort(key=lambda x: x[1])  # Sort by distance
            print(f"  Nearby platforms: {len(nearby_platforms)}")
            for i, (pos, dist) in enumerate(nearby_platforms[:3]):  # Show closest 3
                print(f"    {i+1}. Position {pos}, distance {dist:.1f}")
            print()
        
        # Check for bounce (velocity change from positive to negative)
        if prev_vel > 0 and new_vel < 0:
            print(f"🎾 BOUNCE at frame {frames_run}:")
            print(f"   Velocity: {prev_vel:.1f} → {new_vel:.1f}")
            print(f"   Position: {new_pos}")
            print(f"   Platforms: {new_platform_count}")
            
        # Check for significant platform count drops
        if new_platform_count < prev_platform_count - 5:
            print(f"⚠️  PLATFORM DROP at frame {frames_run}:")
            print(f"   Count: {prev_platform_count} → {new_platform_count}")
            print(f"   Doodler pos: {new_pos}")
            
        # Check if doodler is falling too fast without platforms
        if new_vel > 20 and new_platform_count < 5:
            print(f"🚨 CRITICAL: Fast fall with few platforms at frame {frames_run}:")
            print(f"   Velocity: {new_vel:.1f}")
            print(f"   Platform count: {new_platform_count}")
            print(f"   Position: {new_pos}")
            
            # List all remaining platforms
            print(f"   Remaining platforms:")
            for i, platform in enumerate(game.platforms):
                print(f"     {i+1}. {platform.rect.center}")
            break
        
        frames_run += 1
        
        # Check for game over
        if game.game_over:
            print(f"\n💀 GAME OVER at frame {frames_run}")
            print(f"   Final position: {new_pos}")
            print(f"   Final velocity: {new_vel:.1f}")
            print(f"   Final platform count: {new_platform_count}")
            break
    
    # Final summary
    print(f"\n📊 DEBUG SUMMARY")
    print("=" * 30)
    print(f"Frames run: {frames_run}")
    print(f"Game over: {game.game_over}")
    print(f"Final platform count: {len(game.platforms)}")
    print(f"Final doodler state:")
    print(f"  Position: {game.doodler.rect.center}")
    print(f"  Velocity: {game.doodler.vel_y:.1f}")
    print(f"  Camera Y: {game.camera_y:.1f}")
    
    pygame.quit()

if __name__ == "__main__":
    debug_platform_issue()