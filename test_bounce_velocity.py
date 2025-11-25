#!/usr/bin/env python3
"""
Test doodler velocity after first bounce
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_bounce_velocity():
    """Test doodler velocity behavior after first bounce"""
    print("🔍 BOUNCE VELOCITY TEST")
    print("=" * 25)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Tracking velocity around first bounce...")
        
        bounce_occurred = False
        velocity_log = []
        
        # Run simulation for first bounce
        for frame in range(100):
            old_vel = game.doodler.vel_y
            old_y = game.doodler.rect.y
            
            # Update doodler only first (to see raw velocity)
            game.doodler.update()
            
            # Log velocity every frame around bounce
            velocity_log.append((frame, game.doodler.rect.y, game.doodler.vel_y))
            
            # Handle collisions
            collision_result = game.handle_collisions()
            game.update_camera()
            
            # Detect bounce
            if old_vel > 0 and game.doodler.vel_y < 0 and not bounce_occurred:
                bounce_occurred = True
                bounce_frame = frame
                print(f"\n🎯 Bounce detected at frame {frame}!")
                print(f"   Before bounce: vel={old_vel:.2f}")
                print(f"   After bounce: vel={game.doodler.vel_y:.2f}")
                print(f"   Velocity change: {game.doodler.vel_y - old_vel:.2f}")
                
                # Show velocity history around bounce
                start_idx = max(0, frame - 5)
                end_idx = min(len(velocity_log), frame + 10)
                
                print(f"\n   Velocity history around bounce:")
                for i in range(start_idx, end_idx):
                    f, y, vel = velocity_log[i]
                    marker = ">>> " if f == frame else "    "
                    print(f"{marker}Frame {f:2d}: Y={y:6.1f}, Vel={vel:7.2f}")
                break
        
        if not bounce_occurred:
            print("No bounce detected in 100 frames")
            return False
        
        # Continue tracking velocity after bounce
        print(f"\n📊 Velocity progression after bounce:")
        for frame in range(bounce_frame + 1, bounce_frame + 20):
            if frame >= len(velocity_log):
                game.doodler.update()
                velocity_log.append((frame, game.doodler.rect.y, game.doodler.vel_y))
                
            f, y, vel = velocity_log[frame]
            print(f"   Frame {f:2d}: Y={y:6.1f}, Vel={vel:7.2f}")
            
            # Check if velocity becomes extreme
            if abs(vel) > 50:
                print(f"   ⚠️  Extreme velocity detected!")
                break
        
        # Analyze the bounce
        _, bounce_y, bounce_vel = velocity_log[bounce_frame]
        
        print(f"\n🔍 Bounce Analysis:")
        print(f"   Bounce velocity: {bounce_vel:.2f}")
        print(f"   Expected jump height: ~{abs(bounce_vel) * 8:.0f} pixels")  # Rough estimate
        print(f"   Bounce position: Y={bounce_y}")
        
        # Check if this is reasonable
        if abs(bounce_vel) > 20:
            print(f"   ⚠️  Velocity seems too high for normal jump!")
        elif abs(bounce_vel) < 10:
            print(f"   ⚠️  Velocity seems too low for effective jump!")
        else:
            print(f"   ✅ Velocity seems reasonable")
            
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_bounce_velocity()
    print(f"\n✅ Velocity analysis complete")