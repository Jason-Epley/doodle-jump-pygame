
import pygame
import sys
sys.path.append(".")

pygame.init()

from doodle_jump import Game

# Initialize game
game = Game()
game.start_game()

print(f"Platforms created: {len(game.platforms)}")
print(f"Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
print(f"Doodler velocity: {game.doodler.vel_y}")

# Check if spatial structures have platforms
print(f"Spatial grid stats: {game.spatial_grid.get_stats()}")

# Test collision detection
collision_result = game.optimized_collision_detection()
print(f"Collision detection result: {collision_result is not None}")

pygame.quit()
print("Test completed successfully!")
