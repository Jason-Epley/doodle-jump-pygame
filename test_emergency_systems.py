#!/usr/bin/env python3
"""
Test emergency platform system activation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_emergency_systems():
    """Test if emergency platform systems are activated when needed"""
    print("🚨 EMERGENCY PLATFORM SYSTEM TEST")
    print("=" * 35)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        # Wait for first bounce
        bounce_occurred = False
        for frame in range(50):
            old_vel = game.doodler.vel_y
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            
            if old_vel > 0 and game.doodler.vel_y < 0 and not bounce_occurred:
                bounce_occurred = True
                break
        
        if not bounce_occurred:
            print("No bounce occurred - test invalid")
            return False
        
        print(f"First bounce detected, now testing emergency systems...")
        
        # Continue simulation and manually check emergency conditions
        emergency_calls = 0
        reachable_history = []
        
        for frame in range(100):
            old_platform_count = len(game.platforms)
            
            # Update game
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            game.optimize_platforms()
            
            # Manually check emergency conditions (same logic as emergency_platform_check)
            doodler_x = game.doodler.rect.centerx
            doodler_y = game.doodler.rect.y
            
            reachable_count = 0
            max_horizontal_reach = 5 * 20  # DOODLER_SPEED * 20
            
            for platform in game.platforms:
                vertical_distance = abs(platform.rect.y - doodler_y)
                horizontal_distance = abs(platform.rect.centerx - doodler_x)
                
                if vertical_distance <= 150 and horizontal_distance <= max_horizontal_reach:
                    reachable_count += 1
            
            reachable_history.append((frame, doodler_y, reachable_count))
            
            # Check if platforms were added (indicating emergency system activation)
            if len(game.platforms) > old_platform_count:
                print(f"Frame {frame}: Platforms added ({old_platform_count} → {len(game.platforms)})")
                emergency_calls += 1
            
            # Log reachable platforms every 10 frames
            if frame % 10 == 0:
                print(f"Frame {frame}: Doodler Y={doodler_y:5.0f}, Reachable={reachable_count:2d}, Total={len(game.platforms):3d}")
            
            # Stop if doodler falls too far
            if doodler_y > 1500:
                print(f"Doodler fell too far: Y={doodler_y}")
                break
                
            if game.game_over:
                print(f"Game over at frame {frame}")
                break
        
        # Analysis
        zero_reachable_frames = sum(1 for _, _, count in reachable_history if count == 0)
        total_frames = len(reachable_history)
        
        print(f"\n📊 Emergency System Analysis:")
        print(f"   Frames with 0 reachable platforms: {zero_reachable_frames}/{total_frames}")
        print(f"   Emergency activations detected: {emergency_calls}")
        print(f"   Final platform count: {len(game.platforms)}")
        
        if zero_reachable_frames > 10 and emergency_calls == 0:
            print(f"   ❌ Emergency systems failed to activate when needed!")
            return False
        elif emergency_calls > 0:
            print(f"   ✅ Emergency systems activated {emergency_calls} times")
            return True
        else:
            print(f"   ℹ️  No emergency conditions detected")
            return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_emergency_systems()
    print(f"\n{'✅ Emergency systems working' if success else '❌ Emergency systems not working'}")