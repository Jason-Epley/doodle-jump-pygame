#!/usr/bin/env python3
"""
Diagnostic test to see what's happening with doodler velocity.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_velocity_diagnostic():
    """Diagnose doodler velocity behavior"""
    print("🔍 VELOCITY DIAGNOSTIC TEST")
    print("=" * 25)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Initial doodler velocity: {game.doodler.vel_y}")
        print(f"Gravity constant: {getattr(game, 'GRAVITY', 'not found')}")
        
        # Check doodler's gravity/update behavior
        if hasattr(game.doodler, '__dict__'):
            print(f"Doodler attributes: {list(game.doodler.__dict__.keys())}")
        
        # Run for just a few seconds and watch velocity closely
        for frame in range(180):  # 3 seconds
            old_vel = game.doodler.vel_y
            old_y = game.doodler.rect.y
            
            # Update doodler only
            game.doodler.update()
            
            # Log every 10 frames
            if frame % 10 == 0 or abs(game.doodler.vel_y) > 50:
                print(f"Frame {frame:3d}: Y={game.doodler.rect.y:6.1f}, Vel={game.doodler.vel_y:6.2f}, ΔVel={game.doodler.vel_y - old_vel:6.2f}")
            
            # Check for explosive velocity
            if abs(game.doodler.vel_y) > 100:
                print(f"⚠️  EXPLOSIVE VELOCITY at frame {frame}!")
                print(f"   Previous vel: {old_vel}")
                print(f"   Current vel: {game.doodler.vel_y}")
                print(f"   Velocity change: {game.doodler.vel_y - old_vel}")
                break
            
            # Check if doodler stopped updating properly
            if old_y == game.doodler.rect.y and abs(game.doodler.vel_y) > 0.1:
                print(f"⚠️  Doodler stopped moving but has velocity at frame {frame}")
                break
        
        print(f"\nFinal doodler state:")
        print(f"  Y position: {game.doodler.rect.y}")
        print(f"  Velocity: {game.doodler.vel_y}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_velocity_diagnostic()
    print(f"\n✅ Diagnostic complete")