#!/usr/bin/env python3
"""Live gameplay diagnostic - shows platform positions and collision status"""
import pygame
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, GameState

pygame.init()

game = Game()
game.game_mode = GameMode.NORMAL
game.set_platform_limits_for_mode()
game.game_state = GameState.PLAYING
game.init_game_objects()

clock = pygame.time.Clock()
frame_count = 0
max_frames = 300  # 5 seconds at 60 FPS

print("Starting live gameplay diagnostic...")
print("Watch for starting platform removal and collision issues\n")

while game.running and frame_count < max_frames:
    dt = clock.tick(60) / 1000.0
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game.running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                game.running = False
    
    # Update
    if not game.paused and not game.game_over:
        game.doodler.update()
        game.platforms.update()
        game.update_camera()
        game.handle_collisions()
        
        # Diagnostic output every 30 frames (0.5 seconds)
        if frame_count % 30 == 0:
            print(f"\n--- Frame {frame_count} ---")
            print(f"Doodler: Y={game.doodler.rect.y}, VelY={game.doodler.vel_y:.1f}, CenterX={game.doodler.rect.centerx}")
            print(f"Camera: Y={game.camera_y}")
            print(f"Platform count: {len(game.platforms)}")
            
            # Check starting platform
            starting_plat = None
            for p in game.platforms:
                if getattr(p, 'is_starting_platform', False):
                    starting_plat = p
                    break
            
            if starting_plat:
                print(f"[OK] Starting platform exists: Y={starting_plat.rect.y}")
                camera_bottom = game.camera_y + 600  # SCREEN_HEIGHT
                off_camera = starting_plat.rect.y > camera_bottom + 50
                doodler_ascent = starting_plat.rect.y - game.doodler.rect.y
                print(f"   Off-camera: {off_camera}, Ascent: {doodler_ascent}px")
            else:
                print(f"[ERROR] Starting platform MISSING!")
            
            # Check platforms near doodler
            nearby_platforms = []
            for p in game.platforms:
                if abs(p.rect.y - game.doodler.rect.y) < 200:
                    h_dist = abs((p.rect.x + 80) - game.doodler.rect.centerx)
                    v_dist = abs(p.rect.y - game.doodler.rect.bottom)
                    nearby_platforms.append((p, h_dist, v_dist))
            
            if nearby_platforms:
                print(f"Nearby platforms ({len(nearby_platforms)}):")
                for p, h, v in sorted(nearby_platforms, key=lambda x: x[2])[:3]:
                    print(f"  Y={p.rect.y}, H-dist={h}px, V-dist={v}px")
            
            if game.game_over:
                print("[ERROR] GAME OVER!")
                break
    
    # Draw
    bg_color = game.get_color('CUSTOM_BACKGROUND') if hasattr(game, 'get_color') else (173, 216, 230)
    game.screen.fill(bg_color)
    game.platforms.draw(game.screen)
    game.all_sprites.draw(game.screen)
    
    # Draw diagnostic text
    font = pygame.font.Font(None, 24)
    text = font.render(f"Frame: {frame_count} | Platforms: {len(game.platforms)} | Doodler Y: {game.doodler.rect.y}", True, (255, 255, 255))
    game.screen.blit(text, (10, 10))
    
    pygame.display.flip()
    frame_count += 1

print(f"\nDiagnostic complete. Ran {frame_count} frames.")
print(f"Final game over status: {game.game_over}")

pygame.quit()
