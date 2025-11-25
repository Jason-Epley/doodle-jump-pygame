#!/usr/bin/env python3
"""
Test script to simulate actual gameplay and check for platform availability
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, JUMP_POWER, GRAVITY, SCREEN_HEIGHT

def test_gameplay_ascent():
    """Test actual gameplay to see if doodler can ascend through platform interactions"""
    print("Testing gameplay ascent with platform interactions...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        print(f"✅ Game started in Normal mode")
        print(f"✅ Initial platforms: {len(game.platforms)}")
        
        # Show initial platform positions
        platform_ys = [p.rect.y for p in game.platforms]
        platform_ys.sort()
        print(f"✅ Platform Y positions: {platform_ys[:10]}")  # Show first 10
        
        # Track doodler progress over time
        initial_y = game.doodler.rect.y
        initial_camera_y = game.camera_y
        
        print(f"✅ Initial doodler Y: {initial_y}")
        print(f"✅ Initial camera Y: {initial_camera_y}")
        
        # Simulate gameplay for several seconds
        frames_simulated = 0
        jump_count = 0
        highest_position = initial_y
        positions = []
        
        print(f"\n🎮 Simulating gameplay...")
        
        for frame in range(600):  # 10 seconds at 60 FPS
            if game.game_state.name == "PLAYING" and not game.paused:
                
                # Track positions
                current_y = game.doodler.rect.y
                current_camera_y = game.camera_y
                
                positions.append((frame, current_y, current_camera_y, game.doodler.vel_y))
                
                if current_y < highest_position:
                    highest_position = current_y
                
                # Update game
                old_vel_y = game.doodler.vel_y
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Handle collisions
                game.handle_collisions()
                
                # Check if a jump occurred
                if old_vel_y > 0 and game.doodler.vel_y < 0:
                    jump_count += 1
                    if jump_count <= 5:  # Show first 5 jumps
                        print(f"   Jump #{jump_count} at frame {frame}: y={current_y}, new_vel_y={game.doodler.vel_y}")
                
                # Update camera
                game.update_camera()
                
                frames_simulated += 1
                
                # Check every 60 frames (1 second)
                if frame % 60 == 0 and frame > 0:
                    progress = initial_y - current_y
                    camera_progress = initial_camera_y - current_camera_y
                    print(f"   Second {frame//60}: y={current_y}, progress={progress:.0f}px, camera_progress={camera_progress:.0f}px, jumps={jump_count}")
        
        # Analysis
        total_ascent = initial_y - highest_position
        final_y = positions[-1][1] if positions else initial_y
        final_progress = initial_y - final_y
        
        print(f"\n📊 Gameplay Analysis:")
        print(f"   • Frames simulated: {frames_simulated}")
        print(f"   • Total jumps detected: {jump_count}")
        print(f"   • Highest position reached: {highest_position}")
        print(f"   • Total ascent: {total_ascent:.0f} pixels")
        print(f"   • Final position: {final_y}")
        print(f"   • Net progress: {final_progress:.0f} pixels")
        print(f"   • Final platform count: {len(game.platforms)}")
        
        # Check platform availability
        doodler_y = game.doodler.rect.y
        platforms_above = [p for p in game.platforms if p.rect.y < doodler_y]
        platforms_below = [p for p in game.platforms if p.rect.y > doodler_y]
        
        print(f"   • Platforms above doodler: {len(platforms_above)}")
        print(f"   • Platforms below doodler: {len(platforms_below)}")
        
        # Results
        if jump_count == 0:
            print("❌ PROBLEM: No jumps detected - doodler never landed on platforms!")
        elif total_ascent <= 0:
            print("❌ PROBLEM: Doodler did not ascend - kept falling!")
        elif jump_count < 5:
            print("⚠️  ISSUE: Very few jumps detected - platform availability problem?")
        else:
            print("✅ SUCCESS: Doodler successfully jumping and ascending!")
        
        return jump_count > 0 and total_ascent > 0
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_gameplay_ascent()
    sys.exit(0 if success else 1)