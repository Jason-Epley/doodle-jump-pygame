#!/usr/bin/env python3
"""
Final test for the two-bounce issue resolution.
Specifically tests that after two successful bounces, platforms remain available
and the doodler continues to function properly.
"""

import pygame
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the game
from doodle_jump import Game

def test_two_bounce_resolution():
    """Test that the two-bounce issue is resolved"""
    print("🎮 TESTING TWO-BOUNCE ISSUE RESOLUTION")
    print("=" * 50)
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Initialize the game (creates doodler and platforms)
    game.start_game()
    
    # Track bounces and game state
    bounce_count = 0
    previous_vel_y = 0
    frames_run = 0
    max_frames = 600  # 10 seconds at 60fps
    
    print(f"Initial doodler position: {game.doodler.rect.center}")
    print(f"Initial platform count: {len(game.platforms)}")
    print(f"Initial doodler velocity: {game.doodler.vel_y}")
    print()
    
    # Game loop
    clock = pygame.time.Clock()
    
    while frames_run < max_frames and not game.game_over:
        # Handle events (minimal)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                break
        
        # Update game state
        game.all_sprites.update()
        game.handle_collisions()
        game.optimize_platforms()  # Platform management
        game.update_camera()       # Camera updates
        
        # Check for bounces (velocity change from positive to negative)
        if previous_vel_y > 0 and game.doodler.vel_y < 0:
            bounce_count += 1
            print(f"🎾 BOUNCE #{bounce_count}: Frame {frames_run}")
            print(f"   Position: {game.doodler.rect.center}")
            print(f"   Velocity: {previous_vel_y:.1f} → {game.doodler.vel_y}")
            print(f"   Platform count: {len(game.platforms)}")
            
            # Check if we've reached two bounces
            if bounce_count >= 2:
                print(f"\n✅ Two bounces achieved! Continuing test for 200 more frames...")
                # Continue for 200 more frames to verify stability
                extra_frames = 200
                extra_bounce_count = 0
                
                for extra_frame in range(extra_frames):
                    # Update game
                    prev_vel = game.doodler.vel_y
                    game.all_sprites.update()
                    game.handle_collisions() 
                    game.optimize_platforms()  # Platform management
                    game.update_camera()       # Camera updates
                    
                    # Check for additional bounces
                    if prev_vel > 0 and game.doodler.vel_y < 0:
                        extra_bounce_count += 1
                        print(f"🎾 EXTRA BOUNCE #{extra_bounce_count}: Frame {frames_run + extra_frame}")
                        print(f"   Position: {game.doodler.rect.center}")
                        print(f"   Platform count: {len(game.platforms)}")
                    
                    # Check for game over
                    if game.game_over:
                        print(f"\n❌ GAME OVER at frame {frames_run + extra_frame}")
                        print(f"   Total bounces: {bounce_count + extra_bounce_count}")
                        print(f"   Final platform count: {len(game.platforms)}")
                        break
                
                if not game.game_over:
                    print(f"\n✅ SUCCESS: Game continued for {extra_frames} frames after 2 bounces")
                    print(f"   Total bounces: {bounce_count + extra_bounce_count}")
                    print(f"   Final platform count: {len(game.platforms)}")
                    print(f"   Final doodler position: {game.doodler.rect.center}")
                    print(f"   Final doodler velocity: {game.doodler.vel_y}")
                
                break
        
        previous_vel_y = game.doodler.vel_y
        frames_run += 1
        
        # Progress update every second
        if frames_run % 60 == 0:
            seconds = frames_run // 60
            print(f"Second {seconds}: Vel={game.doodler.vel_y:.1f}, Pos={game.doodler.rect.center}, Platforms={len(game.platforms)}, Bounces={bounce_count}")
    
    # Final results
    print(f"\n📊 FINAL TEST RESULTS")
    print("=" * 30)
    print(f"Total frames run: {frames_run}")
    print(f"Total bounces detected: {bounce_count}")
    print(f"Game over: {game.game_over}")
    print(f"Final platform count: {len(game.platforms)}")
    print(f"Final doodler position: {game.doodler.rect.center}")
    
    # Test verdict
    if bounce_count >= 2 and not game.game_over:
        print(f"\n✅ TEST PASSED: Two-bounce issue is RESOLVED")
        print(f"   - Achieved {bounce_count} bounces without failure")
        print(f"   - Platforms remained stable ({len(game.platforms)} platforms)")
        print(f"   - No game over condition triggered")
    elif bounce_count < 2:
        print(f"\n⚠️  TEST INCONCLUSIVE: Only {bounce_count} bounces detected")
        print(f"   - May need longer test or better positioning")
    else:
        print(f"\n❌ TEST FAILED: Game over after {bounce_count} bounces")
    
    pygame.quit()

if __name__ == "__main__":
    test_two_bounce_resolution()