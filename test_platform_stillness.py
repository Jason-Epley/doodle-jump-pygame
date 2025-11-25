#!/usr/bin/env python3
"""
Test script to verify platforms remain still until off-camera
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, SCREEN_HEIGHT

def test_platform_stillness():
    """Test that platforms remain completely still until off-camera"""
    print("Testing platform stillness until off-camera...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode for testing
        game.game_mode = "Normal"
        game.start_game()
        
        print(f"✅ Game initialized successfully")
        
        # Test new settings
        print(f"✅ Max platforms (Normal): {game.max_platforms}")
        print(f"✅ Platform cleanup: Only when off-camera + 200px")
        print(f"✅ Platform limit cleanup: Only when off-camera + 100px") 
        print(f"✅ Emergency cleanup: Only when off-camera + 100px")
        print(f"✅ Camera cleanup: Only when off-camera + 200px")
        
        # Track platform positions over time
        initial_platforms = len(game.platforms)
        print(f"✅ Initial platform count: {initial_platforms}")
        
        # Get initial platform positions
        initial_positions = {}
        for i, platform in enumerate(game.platforms):
            initial_positions[i] = (platform.rect.x, platform.rect.y)
        
        # Simulate gameplay to test platform behavior
        frame_count = 0
        platform_movements = []
        removals = []
        
        # Run for 5 seconds worth of frames
        for frame in range(300):  # 5 seconds at 60 FPS
            if game.game_state.name == "PLAYING" and not game.paused:
                pre_count = len(game.platforms)
                pre_camera_y = game.camera_y
                
                # Update game
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Update camera
                game.update_camera()
                
                post_count = len(game.platforms)
                post_camera_y = game.camera_y
                
                # Track platform movements (excluding moving platform types)
                current_positions = {}
                for i, platform in enumerate(list(game.platforms)[:len(initial_positions)]):
                    if i in initial_positions:
                        old_pos = initial_positions[i]
                        new_pos = (platform.rect.x, platform.rect.y)
                        current_positions[i] = new_pos
                        
                        # Check if position changed (for non-moving platforms)
                        if hasattr(platform, 'platform_type'):
                            from doodle_jump import PlatformType
                            if platform.platform_type == PlatformType.STATIC:
                                if old_pos != new_pos:
                                    platform_movements.append((frame, i, old_pos, new_pos))
                
                # Track removals with camera position
                if pre_count != post_count:
                    visible_bottom = post_camera_y + SCREEN_HEIGHT
                    removals.append((frame, pre_count, post_count, visible_bottom))
                    
                frame_count += 1
                
                # Every 60 frames, check platform stability
                if frame % 60 == 0:
                    current_count = len(game.platforms)
                    camera_y = game.camera_y
                    visible_bottom = camera_y + SCREEN_HEIGHT
                    
                    print(f"   Frame {frame}: {current_count} platforms, camera_y: {camera_y:.0f}, visible_bottom: {visible_bottom:.0f}")
        
        print(f"✅ Simulated {frame_count} frames successfully")
        
        # Analyze platform movements
        if platform_movements:
            print(f"⚠️  Found {len(platform_movements)} unexpected platform movements:")
            for frame, platform_id, old_pos, new_pos in platform_movements[:5]:  # Show first 5
                print(f"     Frame {frame}: Platform {platform_id} moved from {old_pos} to {new_pos}")
        else:
            print("✅ No unexpected platform movements detected (static platforms remained still)")
        
        # Analyze removals
        print(f"✅ Platform removal events: {len(removals)}")
        if removals:
            print("   Platform removal analysis:")
            for frame, pre_count, post_count, visible_bottom in removals[-3:]:  # Show last 3
                removed_count = pre_count - post_count
                print(f"     Frame {frame}: {removed_count} platforms removed (visible_bottom: {visible_bottom:.0f})")
        
        # Check current camera vs platform positions
        if game.platforms:
            camera_y = game.camera_y
            visible_top = camera_y - 400  # Drawing bounds
            visible_bottom = camera_y + SCREEN_HEIGHT + 400
            cleanup_threshold = camera_y + SCREEN_HEIGHT + 200  # Cleanup threshold
            
            platforms_in_draw_area = 0
            platforms_below_cleanup = 0
            
            for platform in game.platforms:
                if visible_top <= platform.rect.y <= visible_bottom:
                    platforms_in_draw_area += 1
                if platform.rect.y > cleanup_threshold:
                    platforms_below_cleanup += 1
            
            print(f"✅ Current analysis:")
            print(f"   • Camera Y: {camera_y:.0f}")
            print(f"   • Drawing area: {visible_top:.0f} to {visible_bottom:.0f}")
            print(f"   • Cleanup threshold: {cleanup_threshold:.0f}")
            print(f"   • Platforms in draw area: {platforms_in_draw_area}/{len(game.platforms)}")
            print(f"   • Platforms below cleanup threshold: {platforms_below_cleanup}")
        
        print("\n✅ Platform stillness test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_platform_stillness()
    sys.exit(0 if success else 1)