"""Debug collision detection to see why platforms aren't bouncing"""
import pygame
import sys

# Add the current directory to path
sys.path.insert(0, '.')

from doodle_jump import Game, GameMode

def main():
    pygame.init()
    
    # Create game
    game = Game()
    
    # Start the game (initializes doodler, platforms, etc.)
    game.start_game()
    
    screen = game.screen
    clock = game.clock
    
    frame = 0
    max_frames = 300
    
    print("=" * 80)
    print("COLLISION DETECTION DEBUG TEST")
    print("=" * 80)
    print(f"Starting position: Doodler Y={game.doodler.rect.y}, VelY={game.doodler.vel_y}")
    print(f"Platforms count: {len(game.platforms)}")
    print(f"Starting platform exists: {any(hasattr(p, 'is_starting_platform') and p.is_starting_platform for p in game.platforms)}")
    print()
    
    running = True
    last_bounce_frame = -999
    
    while running and frame < max_frames:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # Manual game update (like the main game loop does)
        if game.game_state == game.GameState.PLAYING if hasattr(game, 'GameState') else True:
            # Update all sprites (platforms, doodler, etc.)
            game.all_sprites.update()
            
            # Update bounce cooldown
            if hasattr(game, 'bounce_cooldown') and game.bounce_cooldown > 0:
                game.bounce_cooldown -= 1
                if game.bounce_cooldown == 0:
                    game.last_bounce_platform = None
            
            # Call platform optimization (like main loop does)
            if hasattr(game, 'optimize_platforms'):
                game.optimize_platforms()
            
            # Call handle_collisions
            game.handle_collisions()
        
        # Check collision state every 30 frames
        if frame % 30 == 0:
            print(f"\n--- Frame {frame} ---")
            print(f"Doodler: Y={game.doodler.rect.y:.1f}, VelY={game.doodler.vel_y:.2f}, Falling={game.doodler.vel_y > 0}")
            print(f"Doodler rect: {game.doodler.rect}")
            print(f"Platforms: {len(game.platforms)} total")
            print(f"Platforms sprite group: {game.platforms}")
            
            # Check first few platforms
            for i, plat in enumerate(list(game.platforms)[:3]):
                print(f"  Platform {i}: Y={plat.rect.y}, rect={plat.rect}, in sprite group={plat in game.platforms}")
            
            # Check for potential collisions
            if game.doodler.vel_y > 0:
                colliding = pygame.sprite.spritecollide(game.doodler, game.platforms, False)
                print(f"Colliding platforms detected: {len(colliding)}")
                
                if colliding:
                    plat = colliding[0]
                    doodler_bottom = game.doodler.rect.bottom
                    doodler_prev_bottom = doodler_bottom - game.doodler.vel_y
                    platform_top = plat.rect.top
                    
                    condition1 = doodler_prev_bottom <= platform_top + 10
                    condition2 = doodler_bottom >= platform_top - 10
                    condition3 = game.doodler.rect.centerx >= plat.rect.left - 15
                    condition4 = game.doodler.rect.centerx <= plat.rect.right + 15
                    condition5 = game.doodler.vel_y > 0
                    
                    print(f"  Platform at Y={plat.rect.y}, X={plat.rect.x}")
                    print(f"  Doodler bottom: {doodler_bottom:.1f}, prev_bottom: {doodler_prev_bottom:.1f}")
                    print(f"  Platform top: {platform_top}")
                    print(f"  Condition1 (was above): {condition1} (prev_bottom={doodler_prev_bottom:.1f} <= {platform_top + 10})")
                    print(f"  Condition2 (at/below): {condition2} (bottom={doodler_bottom:.1f} >= {platform_top - 10})")
                    print(f"  Condition3 (left overlap): {condition3} (centerx={game.doodler.rect.centerx} >= {plat.rect.left - 15})")
                    print(f"  Condition4 (right overlap): {condition4} (centerx={game.doodler.rect.centerx} <= {plat.rect.right + 15})")
                    print(f"  Condition5 (falling): {condition5}")
                    print(f"  ALL CONDITIONS MET: {condition1 and condition2 and condition3 and condition4 and condition5}")
                    
                    if condition1 and condition2 and condition3 and condition4 and condition5:
                        print(f"  >>> BOUNCE SHOULD OCCUR! <<<")
                        last_bounce_frame = frame
                else:
                    print(f"  No sprite collision detected")
                    # Check if any platforms are nearby
                    nearby = [p for p in game.platforms if abs(p.rect.y - game.doodler.rect.y) < 100]
                    if nearby:
                        print(f"  {len(nearby)} platforms nearby (within 100px):")
                        for p in nearby[:3]:  # Show first 3
                            print(f"    Platform at Y={p.rect.y}, X={p.rect.x}-{p.rect.right}")
        
        # Render (skip to avoid draw errors)
        # game.draw(screen)
        # pygame.display.flip()
        clock.tick(60)
        
        frame += 1
    
    print(f"\n{'=' * 80}")
    print(f"Test completed after {frame} frames")
    print(f"Last bounce frame: {last_bounce_frame}")
    print(f"Final Doodler Y: {game.doodler.rect.y:.1f}, VelY: {game.doodler.vel_y:.2f}")
    print(f"{'=' * 80}")
    
    pygame.quit()

if __name__ == "__main__":
    main()
