
#!/usr/bin/env python3
"""
Simple collision test for falling issue.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_falling_collision():
    """Test if doodler falls through platforms"""
    print("🔍 FALLING COLLISION TEST")
    print("=" * 25)
    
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
        print(f"  Doodler velocity: {game.doodler.vel_y}")
        
        # Check spatial structures
        print(f"\nSpatial structures:")
        grid_cells = len(game.spatial_grid.grid)
        hash_cells = len(game.spatial_hash.hash_table)
        print(f"  Grid cells populated: {grid_cells}")
        print(f"  Hash cells populated: {hash_cells}")
        
        # Count total objects in structures
        total_grid_objects = sum(len(objects) for objects in game.spatial_grid.grid.values())
        total_hash_objects = sum(len(objects) for objects in game.spatial_hash.hash_table.values())
        print(f"  Total grid objects: {total_grid_objects}")
        print(f"  Total hash objects: {total_hash_objects}")
        
        if total_grid_objects == 0:
            print("  ⚠️  Spatial structures empty! Forcing update...")
            game.update_spatial_structures(force_update=True)
            total_grid_after = sum(len(objects) for objects in game.spatial_grid.grid.values())
            print(f"  After update - Grid objects: {total_grid_after}")
        
        # Run simulation to see if doodler falls through
        print(f"\n🎮 Running falling simulation:")
        
        for frame in range(300):  # 5 seconds at 60 FPS
            old_y = game.doodler.rect.y
            old_vel = game.doodler.vel_y
            
            # Update game
            game.doodler.update()
            game.handle_collisions()
            game.update_camera()
            
            # Check every 60 frames (1 second)
            if frame % 60 == 0:
                print(f"  {frame//60}s: Y={game.doodler.rect.y}, Vel={game.doodler.vel_y:.1f}, Camera={game.camera_y:.1f}")
            
            # Check if doodler bounced (collision occurred)
            if old_vel > 0 and game.doodler.vel_y < 0:
                print(f"  ✅ Bounce detected at frame {frame}! Collision working.")
                break
                
            # Check if falling out of bounds
            if game.doodler.rect.y > 1000:
                print(f"  ❌ Doodler fell out of bounds at frame {frame}!")
                print(f"  Final position: Y={game.doodler.rect.y}")
                print(f"  Final velocity: {game.doodler.vel_y}")
                break
                
            # Check for game over
            if game.game_over:
                print(f"  💀 Game over triggered at frame {frame}")
                break
        else:
            print(f"  Test completed - no falling detected")
        
        # Final status
        print(f"\nFinal status:")
        print(f"  Game over: {game.game_over}")
        print(f"  Doodler alive: {game.doodler.rect.y < 800}")
        print(f"  Platform count: {len(game.platforms)}")
        
        return not game.game_over and game.doodler.rect.y < 800
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_falling_collision()
    print(f"\n{'✅ Collision system working' if success else '❌ Collision system broken'}")
