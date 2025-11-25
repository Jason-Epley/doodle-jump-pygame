#!/usr/bin/env python3
"""
Test the final fix: verify platform doesn't disappear after first bounce
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_first_bounce_platform_persistence():
    """Test that platforms don't disappear after doodler's first bounce"""
    pygame.init()
    
    # Create game instance
    game = Game()
    game.init_game_objects()
    
    print("🎮 TESTING FIRST BOUNCE PLATFORM PERSISTENCE")
    print("=" * 50)
    
    # Place doodler above the first platform (falling towards it)
    if len(game.platforms) > 0:
        first_platform = list(game.platforms)[0]
        game.doodler.rect.centerx = first_platform.rect.centerx
        game.doodler.rect.bottom = first_platform.rect.top - 50  # 50 pixels above platform
        game.doodler.velocity_y = 5.0  # Falling velocity
    else:
        # Fallback: create a platform scenario
        game.doodler.rect.y = SCREEN_HEIGHT - 200
        game.doodler.rect.x = SCREEN_WIDTH // 2
        game.doodler.velocity_y = 5.0
    
    initial_platform_count = len(game.platforms)
    print(f"Initial platform count: {initial_platform_count}")
    print(f"Doodler initial position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"Doodler initial velocity: {game.doodler.velocity_y}")
    
    # Track platform state through the bounce
    frame_count = 0
    max_frames = 120  # 2 seconds at 60fps
    bounce_detected = False
    platform_counts = []
    reachable_counts = []
    
    while frame_count < max_frames:
        # Update game state
        game.handle_events()
        game.all_sprites.update()
        
        # Simulate collision detection when doodler is falling and hits platform
        if game.doodler.velocity_y > 0:  # Doodler is falling
            for platform in game.platforms:
                if (game.doodler.rect.colliderect(platform.rect) and 
                    game.doodler.rect.centery <= platform.rect.top + 10):
                    # Simulate bounce
                    game.doodler.velocity_y = -16.0
                    game.doodler.rect.bottom = platform.rect.top
                    break
        
        # Call safety systems
        game.check_game_over()  # Safety net
        game.emergency_platform_check()  # Emergency generation
        
        current_platform_count = len(game.platforms)
        platform_counts.append(current_platform_count)
        
        # Count reachable platforms
        reachable_count = 0
        max_horizontal_reach = 100
        
        for platform in game.platforms:
            vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
            horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
            
            if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                reachable_count += 1
        
        reachable_counts.append(reachable_count)
        
        # Detect bounce (velocity changes from negative to positive)
        if frame_count > 10 and game.doodler.velocity_y > 0 and not bounce_detected:
            bounce_detected = True
            bounce_frame = frame_count
            bounce_platform_count = current_platform_count
            bounce_reachable_count = reachable_count
            
            print(f"\n🏀 BOUNCE DETECTED at frame {bounce_frame}")
            print(f"  Doodle position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            print(f"  Velocity changed to: {game.doodler.velocity_y}")
            print(f"  Platform count: {bounce_platform_count}")
            print(f"  Reachable platforms: {bounce_reachable_count}")
        
        # Check 30 frames after bounce
        if bounce_detected and frame_count == bounce_frame + 30:
            post_bounce_platform_count = current_platform_count
            post_bounce_reachable_count = reachable_count
            
            print(f"\n📊 30 FRAMES AFTER BOUNCE (frame {frame_count})")
            print(f"  Doodle position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            print(f"  Velocity: {game.doodler.velocity_y}")
            print(f"  Platform count: {post_bounce_platform_count}")
            print(f"  Reachable platforms: {post_bounce_reachable_count}")
            
            # The key test: reachable platforms should NOT be zero
            if post_bounce_reachable_count > 0:
                print(f"\n✅ SUCCESS: {post_bounce_reachable_count} reachable platforms after bounce!")
                print("   Platform persistence problem is FIXED!")
                
                # Show platform positions relative to doodler
                print(f"\n   Nearby platforms:")
                nearby_count = 0
                for platform in game.platforms:
                    vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                    horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                    
                    if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                        nearby_count += 1
                        if nearby_count <= 5:  # Show first 5
                            print(f"     Platform {nearby_count}: ({platform.rect.x}, {platform.rect.y}), distances: H={horizontal_distance:.1f}, V={vertical_distance:.1f}")
                
                return True
            else:
                print(f"\n❌ FAILURE: 0 reachable platforms after bounce!")
                print("   Platform persistence problem still exists!")
                return False
        
        frame_count += 1
        
        # Early exit if doodler dies
        if game.doodler.rect.y > SCREEN_HEIGHT + 100:
            print(f"\n💀 Game over at frame {frame_count}")
            print(f"  Final platform count: {current_platform_count}")
            print(f"  Final reachable count: {reachable_count}")
            break
    
    if not bounce_detected:
        print(f"\n❌ No bounce detected in {max_frames} frames!")
        print(f"Final doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
        print(f"Final velocity: {game.doodler.velocity_y}")
        return False
    
    # Summary
    print(f"\n📈 PLATFORM COUNT SUMMARY")
    print(f"  Initial: {platform_counts[0]}")
    print(f"  Maximum: {max(platform_counts)}")
    print(f"  Final: {platform_counts[-1]}")
    
    print(f"\n📈 REACHABLE PLATFORMS SUMMARY")
    print(f"  Initial: {reachable_counts[0]}")
    print(f"  At bounce: {bounce_reachable_count if bounce_detected else 'N/A'}")
    print(f"  Minimum during test: {min(reachable_counts)}")
    
    pygame.quit()
    return False

if __name__ == "__main__":
    result = test_first_bounce_platform_persistence()
    sys.exit(0 if result else 1)