"""
Test Hard Mode platform balance:
- Should start with reasonable platform count (~6-8)
- Should gradually clean up excess platforms during grace period
- Should maintain 6 platforms after grace period ends
- Doodler should not fail due to missing platforms
"""

import pygame
import sys
import time

# Initialize pygame
pygame.init()

# Import game
from doodle_jump import Game, GameState, GameMode

def test_hard_mode_platform_balance():
    """Test that Hard Mode maintains proper platform balance"""
    print("Starting Hard Mode Platform Balance Test...")
    print("=" * 60)
    
    # Create game instance
    game = Game()
    
    # Start Hard Mode
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    game.init_game_objects()
    game.game_state = GameState.PLAYING
    game.game_start_time = time.time()
    
    print(f"Hard Mode max_platforms limit: {game.max_platforms}")
    print(f"Initial platform count: {len(game.platforms)}")
    print()
    
    # Track platform counts and doodler position over 5 seconds
    test_duration = 5.0  # 5 seconds
    frame_count = 0
    start_time = time.time()
    
    platform_counts = []
    doodler_alive = True
    
    while time.time() - start_time < test_duration and doodler_alive:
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
        
        # Track platform count every 0.5s
        elapsed = time.time() - start_time
        if frame_count % 30 == 0:  # Every 0.5s at 60 FPS
            platform_count = len(game.platforms)
            platform_counts.append((elapsed, platform_count))
            
            # Log platform count
            grace_status = "GRACE" if elapsed < 3.0 else "NORMAL"
            print(f"t={elapsed:.2f}s ({grace_status}): {platform_count} platforms on screen")
        
        # Check if doodler died
        if game.game_over:
            doodler_alive = False
            print(f"\n⚠️ DOODLER DIED at t={elapsed:.2f}s!")
            print(f"Platform count at death: {len(game.platforms)}")
            print(f"Doodler position: Y={game.doodler.rect.y}")
            
            # Check for reachable platforms
            reachable = 0
            for platform in game.platforms:
                h_dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
                v_dist = abs(platform.rect.y - game.doodler.rect.y)
                if h_dist <= 100 and v_dist <= 150:
                    reachable += 1
            print(f"Reachable platforms at death: {reachable}")
        
        frame_count += 1
        game.clock.tick(60)
    
    print()
    print("=" * 60)
    print("Test Summary:")
    print(f"Final platform count: {len(game.platforms)}")
    print(f"Doodler survived: {doodler_alive}")
    print()
    
    # Analyze results
    print("Platform Count Analysis:")
    grace_counts = [count for t, count in platform_counts if t < 3.0]
    post_grace_counts = [count for t, count in platform_counts if t >= 3.0]
    
    if grace_counts:
        print(f"  During grace (0-3s):")
        print(f"    Average: {sum(grace_counts) / len(grace_counts):.1f}")
        print(f"    Min: {min(grace_counts)}, Max: {max(grace_counts)}")
    
    if post_grace_counts:
        print(f"  Post-grace (3s+):")
        print(f"    Average: {sum(post_grace_counts) / len(post_grace_counts):.1f}")
        print(f"    Min: {min(post_grace_counts)}, Max: {max(post_grace_counts)}")
    
    print()
    
    # Validation
    print("Validation:")
    
    # Check 1: Should not exceed max_platforms significantly during grace
    max_during_grace = max(grace_counts) if grace_counts else 0
    if max_during_grace <= game.max_platforms + 3:
        print(f"  ✓ Grace period platforms reasonable (max {max_during_grace} vs limit {game.max_platforms})")
    else:
        print(f"  ✗ Too many platforms during grace ({max_during_grace} vs limit {game.max_platforms})")
    
    # Check 2: Should stabilize at max_platforms after grace
    if post_grace_counts:
        avg_post_grace = sum(post_grace_counts) / len(post_grace_counts)
        if abs(avg_post_grace - game.max_platforms) <= 2:
            print(f"  ✓ Post-grace platforms stable (avg {avg_post_grace:.1f} vs limit {game.max_platforms})")
        else:
            print(f"  ✗ Post-grace platforms unstable (avg {avg_post_grace:.1f} vs limit {game.max_platforms})")
    
    # Check 3: Doodler should survive
    if doodler_alive:
        print(f"  ✓ Doodler survived test duration")
    else:
        print(f"  ✗ Doodler died during test")
    
    pygame.quit()
    print("\nTest complete!")

if __name__ == "__main__":
    test_hard_mode_platform_balance()
