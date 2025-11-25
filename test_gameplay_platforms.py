import pygame
import time
from collections import Counter
from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT, GameState

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
game = Game()
game.screen = screen
game.game_mode = GameMode.NORMAL
game.start_game()

print("\n=== INITIAL STATE ===")
active_types = [p.platform_type.name for p in game.platforms]
print(f"Active platforms: {Counter(active_types)}")
print(f"Powerups: {len(game.powerups)}")

# Simulate the game running
clock = pygame.time.Clock()
frame_count = 0
last_report = 0

print("\n=== SIMULATING GAMEPLAY ===")
game.game_state = GameState.PLAYING

for i in range(300):  # Run for 5 seconds
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            break
    
    # Update game
    if game.game_state == GameState.PLAYING:
        # Move doodler up
        if game.doodler:
            game.doodler.rect.y -= 5  # Simulate upward movement
            
        # Update camera
        if game.doodler and game.doodler.rect.y < game.camera_y + SCREEN_HEIGHT // 3:
            game.camera_y = game.doodler.rect.y - SCREEN_HEIGHT // 3
            
        # Update platform management
        game.manage_platform_streaming()
        game.update_active_platforms()
        
        # Update sprites
        game.all_sprites.update()
    
    # Report every 60 frames (1 second)
    frame_count += 1
    if frame_count - last_report >= 60:
        last_report = frame_count
        active_types = [p.platform_type.name for p in game.platforms]
        counts = Counter(active_types)
        print(f"Frame {frame_count}: Platforms {counts}, Powerups: {len(game.powerups)}")
    
    clock.tick(60)

print("\n=== FINAL STATE ===")
active_types = [p.platform_type.name for p in game.platforms]
print(f"Active platforms: {Counter(active_types)}")
print(f"Powerups: {len(game.powerups)}")
print(f"Camera Y: {game.camera_y}")
print(f"Path platforms marked active: {sum(1 for p in game.path_platforms if p['active'])}")

pygame.quit()
