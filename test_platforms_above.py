"""
Test that platforms are generated above the Doodler in Hard mode
"""

import pygame
import sys
import time

# Initialize pygame
pygame.init()

# Import game
from doodle_jump import Game, GameState, GameMode

def test_platforms_above_doodler():
    """Test that platforms spawn above doodler as they ascend"""
    print("Testing Platform Generation Above Doodler...")
    print("=" * 60)
    
    # Create game instance
    game = Game()
    
    # Start Hard Mode
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    game.game_state = GameState.PLAYING
    game.game_start_time = time.time()
    
    print(f"Max platforms: {game.max_platforms}")
    print(f"Initial platform count: {len(game.platforms)}")
    print()
    
    # Simulate doodler ascending
    frame_count = 0
    start_time = time.time()
    test_duration = 8.0
    
    last_check_time = 0
    
    while time.time() - start_time < test_duration:
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        
        # Update game
        game.doodler.update()
        game.platforms.update()
        game.update_camera()
        
        # Optimize platforms
        if frame_count % 10 == 0:
            game.optimize_platforms()
        
        # Check platform distribution every second
        elapsed = time.time() - start_time
        if elapsed - last_check_time >= 1.0:
            last_check_time = elapsed
            
            # Count platforms above and below doodler
            doodler_y = game.doodler.rect.y
            above = 0
            below = 0
            visible_above = 0
            
            for platform in game.platforms:
                if platform.rect.y < doodler_y:
                    above += 1
                    # Check if visible on screen
                    if platform.rect.y >= game.camera_y:
                        visible_above += 1
                else:
                    below += 1
            
            print(f"t={elapsed:.1f}s: Total={len(game.platforms)} | Above Doodler={above} (visible={visible_above}) | Below={below} | Score={game.score}")
            
            # Check for failure condition
            if above == 0 and elapsed > 3.0:  # After grace period
                print(f"\n⚠️ PROBLEM: No platforms above doodler at t={elapsed:.1f}s!")
                print(f"Doodler Y: {doodler_y}")
                print(f"Camera Y: {game.camera_y}")
                print(f"Platform positions:")
                for p in game.platforms:
                    print(f"  Platform at Y={p.rect.y} (screen Y={p.rect.y - game.camera_y})")
        
        # Check if doodler died
        if game.game_over:
            print(f"\n⚠️ DOODLER DIED at t={elapsed:.2f}s")
            break
        
        frame_count += 1
        game.clock.tick(60)
    
    print()
    print("=" * 60)
    
    # Final analysis
    doodler_y = game.doodler.rect.y
    above = sum(1 for p in game.platforms if p.rect.y < doodler_y)
    below = sum(1 for p in game.platforms if p.rect.y >= doodler_y)
    
    print("Final Status:")
    print(f"  Platforms above doodler: {above}")
    print(f"  Platforms below doodler: {below}")
    print(f"  Score: {game.score}")
    
    if above > 0:
        print(f"\n✓ SUCCESS: Platforms are being generated above doodler!")
    else:
        print(f"\n✗ FAILURE: No platforms above doodler!")
    
    pygame.quit()

if __name__ == "__main__":
    test_platforms_above_doodler()
