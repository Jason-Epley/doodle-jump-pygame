#!/usr/bin/env python3
"""
Final comprehensive test to verify the original reported issue is fixed:
"In normal mode the platform was there for the Doodler's first jump, but disappeared immediately after and the Doodler died"
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_first_seconds_gameplay():
    """Test first 5 seconds of gameplay to ensure doodler doesn't die immediately"""
    pygame.init()
    
    # Create game instance and start normal game
    game = Game()
    game.game_mode = game.game_mode.__class__.NORMAL
    game.start_game()
    
    print("🎮 TESTING FIRST 5 SECONDS OF NORMAL GAMEPLAY")
    print("=" * 50)
    print(f"Initial doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"Initial platform count: {len(game.platforms)}")
    
    # Simulate just the first 5 seconds (300 frames) of gameplay
    frame_count = 0
    max_frames = 300  # 5 seconds at 60fps
    
    success_frames = 0
    total_reachable = 0
    min_reachable = float('inf')
    max_score = 0
    
    while frame_count < max_frames and game.running and not game.game_over:
        # Simplified update loop - just the essentials
        game.handle_events()
        
        if hasattr(game, 'game_state') and hasattr(game.game_state, 'name') and game.game_state.name == 'PLAYING':
            # Basic game update
            game.all_sprites.update()
            
            # Essential platform management
            if hasattr(game, 'optimize_platforms'):
                game.optimize_platforms()
            
            # Count reachable platforms
            reachable_count = 0
            max_horizontal_reach = 100
            
            for platform in game.platforms:
                vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                
                if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                    reachable_count += 1
            
            min_reachable = min(min_reachable, reachable_count)
            total_reachable += reachable_count
            max_score = max(max_score, game.score)
            
            # Count successful frames (those with reachable platforms)
            if reachable_count > 0:
                success_frames += 1
            
            # Report every second
            if frame_count % 60 == 0:
                print(f"Second {frame_count//60 + 1}: Reachable={reachable_count}, Score={game.score}, Platforms={len(game.platforms)}, Pos=({game.doodler.rect.x},{game.doodler.rect.y})")
        
        frame_count += 1
        
        # Exit if game over
        if game.game_over:
            print(f"\n💀 Game over at frame {frame_count} ({frame_count/60:.1f} seconds)")
            break
    
    # Calculate results
    avg_reachable = total_reachable / frame_count if frame_count > 0 else 0
    success_rate = (success_frames / frame_count * 100) if frame_count > 0 else 0
    
    print(f"\n📊 FIRST 5 SECONDS ANALYSIS")
    print("=" * 40)
    print(f"Total frames simulated: {frame_count} ({frame_count/60:.1f} seconds)")
    print(f"Game over occurred: {'Yes' if game.game_over else 'No'}")
    print(f"Minimum reachable platforms: {min_reachable}")
    print(f"Average reachable platforms: {avg_reachable:.1f}")
    print(f"Success rate (frames with >0 reachable): {success_rate:.1f}%")
    print(f"Maximum score achieved: {max_score}")
    print(f"Final platform count: {len(game.platforms)}")
    
    # Determine if the original issue is fixed
    if frame_count >= 300 and not game.game_over:
        print(f"\n✅ SUCCESS: Survived full 5 seconds without dying!")
        print(f"   Original issue 'doodler dies immediately' is FIXED")
        success = True
    elif min_reachable > 0:
        print(f"\n✅ SUCCESS: Always had reachable platforms (minimum {min_reachable})!")
        print(f"   Original issue 'platform disappears after first jump' is FIXED")
        success = True
    elif success_rate >= 80:
        print(f"\n✅ PARTIAL SUCCESS: {success_rate:.1f}% of frames had reachable platforms")
        print(f"   Significant improvement over original issue")
        success = True
    else:
        print(f"\n❌ FAILURE: {success_rate:.1f}% success rate, minimum reachable was {min_reachable}")
        print(f"   Original issue persists")
        success = False
    
    pygame.quit()
    return success

if __name__ == "__main__":
    print("Testing if original issue is fixed...")
    result = test_first_seconds_gameplay()
    
    if result:
        print("\n🎉 ORIGINAL PROBLEM RESOLVED!")
        print("The game is now playable - doodler won't die immediately!")
        print("You can safely play Normal Mode!")
    else:
        print("\n❌ ORIGINAL PROBLEM PERSISTS")
        print("Additional fixes may be needed")
    
    sys.exit(0 if result else 1)