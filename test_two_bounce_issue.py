#!/usr/bin/env python3
"""
Test to reproduce the issue: "After two bounces the platforms all disappeared and the Doodler died"
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_two_bounce_scenario():
    """Test what happens after doodler bounces twice"""
    pygame.init()
    
    # Create game instance and start normal game
    game = Game()
    game.game_mode = game.game_mode.__class__.NORMAL
    game.start_game()
    
    print("🎮 TESTING TWO BOUNCE SCENARIO")
    print("=" * 50)
    print(f"Initial doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"Initial platform count: {len(game.platforms)}")
    
    # Track bounce events and platform state
    bounce_count = 0
    max_bounces = 3  # Test through 3 bounces to be thorough
    previous_velocity = getattr(game.doodler, 'vel_y', 0)
    platform_states = []
    
    frame_count = 0
    max_frames = 600  # 10 seconds max
    
    while frame_count < max_frames and game.running and not game.game_over and bounce_count < max_bounces:
        # Update game
        game.handle_events()
        
        if hasattr(game, 'game_state') and hasattr(game.game_state, 'name') and game.game_state.name == 'PLAYING':
            game.all_sprites.update()
            
            # Platform management
            if hasattr(game, 'optimize_platforms'):
                game.optimize_platforms()
            
            # Detect bounces (velocity changes from positive/falling to negative/rising)
            current_velocity = getattr(game.doodler, 'vel_y', 0)
            
            if previous_velocity > 5 and current_velocity < -5:  # Bounce detected
                bounce_count += 1
                
                # Count reachable platforms at bounce
                reachable_count = 0
                max_horizontal_reach = 100
                
                for platform in game.platforms:
                    vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                    horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                    
                    if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                        reachable_count += 1
                
                # Record platform state at bounce
                platform_state = {
                    'frame': frame_count,
                    'bounce': bounce_count,
                    'total_platforms': len(game.platforms),
                    'reachable_platforms': reachable_count,
                    'doodler_pos': (game.doodler.rect.x, game.doodler.rect.y),
                    'velocity': current_velocity,
                    'score': game.score
                }
                platform_states.append(platform_state)
                
                print(f"\n🏀 BOUNCE #{bounce_count} at frame {frame_count}")
                print(f"   Doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
                print(f"   Velocity: {previous_velocity:.1f} → {current_velocity:.1f}")
                print(f"   Total platforms: {len(game.platforms)}")
                print(f"   Reachable platforms: {reachable_count}")
                print(f"   Score: {game.score}")
                
                # Show nearest platforms
                if len(game.platforms) > 0:
                    nearest_platforms = []
                    for platform in game.platforms:
                        distance = ((platform.rect.centerx - game.doodler.rect.centerx) ** 2 + 
                                   (platform.rect.centery - game.doodler.rect.centery) ** 2) ** 0.5
                        nearest_platforms.append((distance, platform))
                    
                    nearest_platforms.sort(key=lambda x: x[0])
                    print(f"   Nearest platforms:")
                    for i, (distance, platform) in enumerate(nearest_platforms[:3]):
                        h_dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
                        v_dist = abs(platform.rect.centery - game.doodler.rect.centery)
                        print(f"     {i+1}. Distance={distance:.1f}, H={h_dist:.1f}, V={v_dist:.1f}, Pos=({platform.rect.x}, {platform.rect.y})")
                
                # After second bounce, monitor closely for platform disappearance
                if bounce_count == 2:
                    print(f"\n⚠️  MONITORING AFTER 2ND BOUNCE...")
                    # Monitor for next 60 frames (1 second)
                    monitor_frames = 0
                    while monitor_frames < 60 and not game.game_over:
                        game.handle_events()
                        if hasattr(game, 'game_state') and hasattr(game.game_state, 'name') and game.game_state.name == 'PLAYING':
                            game.all_sprites.update()
                            if hasattr(game, 'optimize_platforms'):
                                game.optimize_platforms()
                        
                        # Check platform count every 10 frames
                        if monitor_frames % 10 == 0:
                            current_reachable = 0
                            for platform in game.platforms:
                                vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                                horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                                if vertical_distance <= 200 and horizontal_distance <= 100:
                                    current_reachable += 1
                            
                            print(f"   +{monitor_frames:2d} frames: Total={len(game.platforms):3d}, Reachable={current_reachable:2d}, Pos=({game.doodler.rect.x},{game.doodler.rect.y})")
                            
                            if len(game.platforms) == 0:
                                print(f"   🚨 ALL PLATFORMS DISAPPEARED at +{monitor_frames} frames!")
                                break
                            
                            if current_reachable == 0 and len(game.platforms) > 0:
                                print(f"   ⚠️  0 REACHABLE PLATFORMS at +{monitor_frames} frames!")
                        
                        monitor_frames += 1
                        frame_count += 1
                        
                        if game.game_over:
                            print(f"   💀 GAME OVER at +{monitor_frames} frames after 2nd bounce!")
                            break
            
            previous_velocity = current_velocity
        
        frame_count += 1
        
        # Exit if game over
        if game.game_over:
            print(f"\n💀 Game over at frame {frame_count} after {bounce_count} bounces")
            break
    
    # Analysis
    print(f"\n📊 TWO BOUNCE ANALYSIS")
    print("=" * 40)
    print(f"Total bounces detected: {bounce_count}")
    print(f"Total frames simulated: {frame_count}")
    print(f"Game over occurred: {'Yes' if game.game_over else 'No'}")
    print(f"Final platform count: {len(game.platforms)}")
    
    if len(platform_states) >= 2:
        bounce1 = platform_states[0]
        bounce2 = platform_states[1]
        
        print(f"\nBounce comparison:")
        print(f"  1st Bounce: {bounce1['total_platforms']} total, {bounce1['reachable_platforms']} reachable")
        print(f"  2nd Bounce: {bounce2['total_platforms']} total, {bounce2['reachable_platforms']} reachable")
        
        platform_change = bounce2['total_platforms'] - bounce1['total_platforms']
        reachable_change = bounce2['reachable_platforms'] - bounce1['reachable_platforms']
        
        print(f"  Platform change: {platform_change:+d}")
        print(f"  Reachable change: {reachable_change:+d}")
        
        # Determine if issue is reproduced
        if game.game_over and bounce_count >= 2:
            print(f"\n❌ ISSUE REPRODUCED: Doodler died after {bounce_count} bounces!")
            if len(game.platforms) == 0:
                print(f"   All platforms disappeared!")
            elif bounce_count >= 2 and platform_states[-1]['reachable_platforms'] == 0:
                print(f"   No reachable platforms after 2nd bounce!")
            success = False
        else:
            print(f"\n✅ ISSUE NOT REPRODUCED: Doodler survived {bounce_count} bounces!")
            success = True
    else:
        print(f"\n⚠️  Insufficient bounces detected ({bounce_count}) to test the issue")
        success = False
    
    pygame.quit()
    return success

if __name__ == "__main__":
    print("Testing two bounce platform disappearance issue...")
    result = test_two_bounce_scenario()
    sys.exit(0 if result else 1)