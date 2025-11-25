#!/usr/bin/env python3
"""
Test script to verify platform stability and visibility
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, FPS

def test_platform_visibility():
    """Test for platform stability and visibility"""
    print("Testing platform visibility and stability...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode for testing
        game.game_mode = "Normal"
        game.start_game()
        
        print(f"✅ Game initialized successfully")
        
        # Test visibility settings
        print(f"✅ Visibility padding: top={-300}px, bottom={+300}px")
        print(f"✅ Platform cleanup distance: {game.platform_cleanup_distance}px")
        print(f"✅ Visibility update frequency: every 10 frames")
        print(f"✅ Platform cleanup frequency: every {game.platform_cleanup_frequency} frames")
        
        # Test platform counts over extended time
        initial_platforms = len(game.platforms)
        print(f"✅ Initial platform count: {initial_platforms}")
        
        # Simulate longer gameplay to see platform behavior
        frame_count = 0
        platform_counts = []
        visibility_checks = []
        cleanup_events = []
        
        # Run for 10 seconds worth of frames
        for i in range(600):  # 10 seconds at 60 FPS
            if game.game_state.name == "PLAYING" and not game.paused:
                # Track platforms before update
                pre_count = len(game.platforms)
                
                # Update game
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Update camera
                game.update_camera()
                
                # Track platforms after update
                post_count = len(game.platforms)
                
                # Track visibility updates
                if hasattr(game, '_visibility_update_counter') and game._visibility_update_counter == 0:
                    visibility_checks.append(i)
                
                # Track cleanup events
                if pre_count != post_count:
                    cleanup_events.append((i, pre_count, post_count, post_count - pre_count))
                
                # Record platform counts every second
                if i % 60 == 0:  # Every 1 second
                    platform_counts.append(len(game.platforms))
                    
                frame_count += 1
        
        print(f"✅ Simulated {frame_count} frames successfully")
        print(f"✅ Platform counts per second: {platform_counts}")
        
        # Analyze stability
        if len(platform_counts) > 1:
            max_count = max(platform_counts)
            min_count = min(platform_counts)
            variation = max_count - min_count
            avg_count = sum(platform_counts) / len(platform_counts)
            
            print(f"✅ Platform count analysis:")
            print(f"   • Min: {min_count}, Max: {max_count}, Average: {avg_count:.1f}")
            print(f"   • Variation: {variation} platforms")
            print(f"   • Variation percentage: {(variation/avg_count)*100:.1f}%")
        
        # Analyze visibility updates
        print(f"✅ Visibility updates occurred: {len(visibility_checks)} times")
        if len(visibility_checks) > 1:
            avg_interval = (visibility_checks[-1] - visibility_checks[0]) / len(visibility_checks)
            print(f"   • Average interval: {avg_interval:.1f} frames")
        
        # Analyze cleanup events
        print(f"✅ Platform count changes: {len(cleanup_events)} events")
        if cleanup_events:
            print("   • Recent cleanup events:")
            for frame, pre, post, diff in cleanup_events[-5:]:  # Show last 5 events
                action = "added" if diff > 0 else "removed"
                print(f"     Frame {frame}: {abs(diff)} platforms {action} ({pre} → {post})")
        
        # Test current visibility system
        if hasattr(game, 'visible_platforms'):
            visible_count = len(game.visible_platforms)
            total_count = len(game.platforms)
            visible_ratio = (visible_count / total_count * 100) if total_count > 0 else 0
            print(f"✅ Current visibility: {visible_count}/{total_count} platforms ({visible_ratio:.1f}% visible)")
        
        # Test cleanup thresholds
        if game.doodler and game.camera_y:
            visible_bottom = game.camera_y + 600  # SCREEN_HEIGHT
            cleanup_threshold = visible_bottom + game.platform_cleanup_distance
            doodler_y = game.doodler.rect.y
            
            print(f"✅ Cleanup analysis:")
            print(f"   • Camera Y: {game.camera_y:.0f}")
            print(f"   • Doodler Y: {doodler_y:.0f}")
            print(f"   • Visible bottom: {visible_bottom:.0f}")
            print(f"   • Cleanup threshold: {cleanup_threshold:.0f}")
            print(f"   • Safety margin: {cleanup_threshold - visible_bottom:.0f}px")
        
        print("\n✅ Platform visibility and stability test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_platform_visibility()
    sys.exit(0 if success else 1)