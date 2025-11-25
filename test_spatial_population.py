#!/usr/bin/env python3
"""
Test spatial structure population for collision detection.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from doodle_jump import Game, GameState, GameMode

def test_spatial_structures():
    """Test if spatial structures are properly populated"""
    print("🔍 SPATIAL STRUCTURE TEST")
    print("=" * 25)
    
    pygame.init()
    
    try:
        game = Game()
        game.state = GameState.PLAYING  
        game.game_mode = GameMode.NORMAL
        
        # Initialize game
        game.init_game_objects()
        
        print(f"Platforms in game: {len(game.platforms)}")
        
        # Check spatial structures
        grid_cells = len(game.spatial_grid.grid)
        hash_cells = len(game.spatial_hash.hash_table)
        
        total_grid_objects = sum(len(objects) for objects in game.spatial_grid.grid.values())
        total_hash_objects = sum(len(objects) for objects in game.spatial_hash.hash_table.values())
        
        print(f"Spatial grid cells: {grid_cells}, objects: {total_grid_objects}")
        print(f"Spatial hash cells: {hash_cells}, objects: {total_hash_objects}")
        
        # Manually check first platform
        if game.platforms:
            first_platform = list(game.platforms)[0]
            print(f"\nTesting first platform at ({first_platform.rect.x}, {first_platform.rect.y})")
            
            # Query spatial structures for this platform
            grid_nearby = game.spatial_grid.query_rect(first_platform.rect)
            hash_nearby = game.spatial_hash.query_rect(first_platform.rect)
            
            print(f"Grid query for platform: {len(grid_nearby)} objects")
            print(f"Hash query for platform: {len(hash_nearby)} objects")
            print(f"Platform in grid results: {first_platform in grid_nearby}")
            
            # Check if any object in hash results matches
            print(f"Hash nearby objects: {hash_nearby}")
            hash_match = first_platform in hash_nearby
            print(f"Platform in hash results: {hash_match}")
            
            # Test doodler collision detection manually
            print(f"\nDoodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            
            # Position doodler overlapping the platform (landing on it)
            game.doodler.rect.centerx = first_platform.rect.centerx
            game.doodler.rect.bottom = first_platform.rect.top + 10  # Overlapping
            game.doodler.vel_y = 10  # Make it falling
            
            print(f"Positioned doodler above platform:")
            print(f"  Doodler: ({game.doodler.rect.x}, {game.doodler.rect.y}) vel={game.doodler.vel_y}")
            print(f"  Platform: ({first_platform.rect.x}, {first_platform.rect.y})")
            
            # Test collision detection
            collision = game.optimized_collision_detection()
            print(f"Collision detection result: {collision is not None}")
            if collision:
                print(f"Collision with platform: {collision == first_platform}")
            
            # Test simple pygame collision
            simple_collision = game.doodler.rect.colliderect(first_platform.rect)
            print(f"Simple pygame collision: {simple_collision}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    test_spatial_structures()
    print(f"\n✅ Test complete")