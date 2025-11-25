#!/usr/bin/env python3
"""
Test collision detection and platform interaction during normal gameplay
"""
import pygame
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from doodle_jump import Game, SCREEN_WIDTH, SCREEN_HEIGHT

def test_platform_interaction():
    """Test platform interaction and collision detection"""
    pygame.init()
    
    # Create game instance and start normal game
    game = Game()
    game.game_mode = game.game_mode.__class__.NORMAL
    game.start_game()
    
    print("🎮 TESTING PLATFORM INTERACTION")
    print("=" * 50)
    print(f"Initial doodler position: ({game.doodler.rect.x}, {game.doodler.rect.y})")
    print(f"Initial platform count: {len(game.platforms)}")
    
    # Show initial doodler velocity
    doodler_vel = getattr(game.doodler, 'vel_y', getattr(game.doodler, 'velocity_y', 'unknown'))
    print(f"Initial doodler velocity: {doodler_vel}")
    
    # Track doodler state changes
    frame_count = 0
    max_frames = 300  # 5 seconds
    
    velocity_changes = []
    platform_collisions = []
    last_velocity = doodler_vel
    
    while frame_count < max_frames and game.running and not game.game_over:
        # Update game
        game.handle_events()
        
        if hasattr(game, 'game_state') and hasattr(game.game_state, 'name') and game.game_state.name == 'PLAYING':
            # Update game objects
            game.all_sprites.update()
            
            # Platform management
            if hasattr(game, 'optimize_platforms'):
                game.optimize_platforms()
            
            # CRITICAL: Call collision detection
            if hasattr(game, 'handle_collisions'):
                game.handle_collisions()
            
            # Get current velocity
            current_vel = getattr(game.doodler, 'vel_y', getattr(game.doodler, 'velocity_y', 0))
            
            # Check for collisions with platforms
            doodler_collisions = pygame.sprite.spritecollide(game.doodler, game.platforms, False)
            if doodler_collisions:
                collision_info = {
                    'frame': frame_count,
                    'doodler_pos': (game.doodler.rect.x, game.doodler.rect.y),
                    'velocity_before': last_velocity,
                    'velocity_after': current_vel,
                    'platform_pos': (doodler_collisions[0].rect.x, doodler_collisions[0].rect.y),
                    'platforms_nearby': len(doodler_collisions)
                }
                platform_collisions.append(collision_info)
                print(f"Frame {frame_count}: COLLISION! Vel: {last_velocity:.1f}→{current_vel:.1f}, Pos: ({game.doodler.rect.x}, {game.doodler.rect.y})")
            
            # Track significant velocity changes (potential bounces)
            if abs(current_vel - last_velocity) > 10:
                velocity_changes.append({
                    'frame': frame_count,
                    'old_vel': last_velocity,
                    'new_vel': current_vel,
                    'change': current_vel - last_velocity,
                    'doodler_pos': (game.doodler.rect.x, game.doodler.rect.y)
                })
                print(f"Frame {frame_count}: Velocity change: {last_velocity:.1f} → {current_vel:.1f} (Δ{current_vel - last_velocity:+.1f})")
            
            # Report every second
            if frame_count % 60 == 0:
                reachable_count = 0
                for platform in game.platforms:
                    vertical_distance = abs(platform.rect.y - game.doodler.rect.y)
                    horizontal_distance = abs(platform.rect.centerx - game.doodler.rect.centerx)
                    if vertical_distance <= 200 and horizontal_distance <= 100:
                        reachable_count += 1
                
                print(f"Second {frame_count//60 + 1}: Vel={current_vel:.1f}, Pos=({game.doodler.rect.x},{game.doodler.rect.y}), Platforms={len(game.platforms)}, Reachable={reachable_count}")
            
            last_velocity = current_vel
        
        frame_count += 1
        
        # Exit if game over
        if game.game_over:
            print(f"\n💀 Game over at frame {frame_count}")
            break
    
    # Analysis
    print(f"\n📊 PLATFORM INTERACTION ANALYSIS")
    print("=" * 40)
    print(f"Total frames: {frame_count}")
    print(f"Platform collisions detected: {len(platform_collisions)}")
    print(f"Velocity changes detected: {len(velocity_changes)}")
    print(f"Game over: {'Yes' if game.game_over else 'No'}")
    print(f"Final platform count: {len(game.platforms)}")
    
    if len(platform_collisions) > 0:
        print(f"\nFirst few collisions:")
        for i, collision in enumerate(platform_collisions[:5]):
            print(f"  {i+1}. Frame {collision['frame']}: Vel {collision['velocity_before']:.1f}→{collision['velocity_after']:.1f}")
    
    if len(velocity_changes) > 0:
        print(f"\nMajor velocity changes:")
        for i, change in enumerate(velocity_changes[:5]):
            print(f"  {i+1}. Frame {change['frame']}: {change['old_vel']:.1f}→{change['new_vel']:.1f} (Δ{change['change']:+.1f})")
    
    # Determine if bouncing is working
    bounces = len([c for c in velocity_changes if c['change'] < -10])  # Upward velocity changes
    
    if bounces >= 2:
        print(f"\n✅ Bouncing detected: {bounces} upward velocity changes")
        
        # Check if platforms disappeared after bounces
        if len(platform_collisions) >= 2 and game.game_over:
            print(f"❌ ISSUE CONFIRMED: Doodler died after {len(platform_collisions)} collisions")
            return False
        else:
            print(f"✅ No platform disappearance issue detected")
            return True
    else:
        print(f"\n⚠️  Limited bouncing detected ({bounces} bounces)")
        print(f"This may indicate collision detection issues")
        
        if len(platform_collisions) == 0:
            print(f"❌ NO COLLISIONS DETECTED - collision system may be broken")
            return False
        else:
            return True
    
    pygame.quit()

if __name__ == "__main__":
    print("Testing platform interaction and collision detection...")
    result = test_platform_interaction()
    sys.exit(0 if result else 1)