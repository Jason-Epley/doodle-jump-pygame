#!/usr/bin/env python3
"""
Test script to diagnose camera behavior during gameplay
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_HEIGHT

def test_camera_behavior():
    """Test camera behavior during doodler movement"""
    print("Testing camera behavior during gameplay...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        print(f"✅ Game started")
        print(f"✅ Scroll threshold: {game.settings.get('scroll_threshold', 200)}")
        print(f"✅ Smooth scrolling: {game.settings.get('scroll_smooth', True)}")
        print(f"✅ Scroll speed: {game.settings.get('scroll_speed', 0.25)}")
        
        # Track initial state
        initial_doodler_y = game.doodler.rect.y
        initial_camera_y = game.camera_y
        initial_target_camera_y = game.target_camera_y
        
        print(f"✅ Initial doodler Y: {initial_doodler_y}")
        print(f"✅ Initial camera Y: {initial_camera_y}")
        print(f"✅ Initial target camera Y: {initial_target_camera_y}")
        
        print(f"\n🎮 Tracking camera behavior...")
        
        frames_tracked = 0
        camera_movements = 0
        
        for frame in range(300):  # 5 seconds
            if game.game_state.name == "PLAYING" and not game.paused:
                
                # Store pre-update values
                pre_doodler_y = game.doodler.rect.y
                pre_camera_y = game.camera_y
                pre_target_camera_y = game.target_camera_y
                pre_screen_y = pre_doodler_y - pre_camera_y
                
                # Update game
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Handle collisions
                game.handle_collisions()
                
                # Update camera
                game.update_camera()
                
                # Store post-update values
                post_doodler_y = game.doodler.rect.y
                post_camera_y = game.camera_y
                post_target_camera_y = game.target_camera_y
                post_screen_y = post_doodler_y - post_camera_y
                
                # Check for camera changes
                camera_changed = abs(post_camera_y - pre_camera_y) > 0.1
                target_changed = abs(post_target_camera_y - pre_target_camera_y) > 0.1
                
                if camera_changed or target_changed:
                    camera_movements += 1
                    if camera_movements <= 10:  # Show first 10 movements
                        print(f"   Frame {frame}: doodler_y={post_doodler_y:.1f}, screen_y={post_screen_y:.1f}, camera_y={post_camera_y:.1f}, target={post_target_camera_y:.1f}")
                
                # Show periodic status
                if frame % 60 == 0 and frame > 0:
                    print(f"   Second {frame//60}: doodler_y={post_doodler_y:.1f}, screen_y={post_screen_y:.1f}, camera_y={post_camera_y:.1f}")
                
                frames_tracked += 1
        
        # Final analysis
        final_doodler_y = game.doodler.rect.y
        final_camera_y = game.camera_y
        final_target_camera_y = game.target_camera_y
        final_screen_y = final_doodler_y - final_camera_y
        
        doodler_travel = initial_doodler_y - final_doodler_y
        camera_travel = final_camera_y - initial_camera_y
        
        print(f"\n📊 Camera Analysis:")
        print(f"   • Frames tracked: {frames_tracked}")
        print(f"   • Camera movements detected: {camera_movements}")
        print(f"   • Doodler travel: {doodler_travel:.1f} pixels")
        print(f"   • Camera travel: {camera_travel:.1f} pixels")
        print(f"   • Final screen position: {final_screen_y:.1f} pixels")
        print(f"   • Final camera Y: {final_camera_y:.1f}")
        print(f"   • Final target camera Y: {final_target_camera_y:.1f}")
        
        # Diagnose issues
        scroll_threshold = game.settings.get("scroll_threshold", 200)
        
        if camera_movements == 0:
            print(f"❌ PROBLEM: Camera never moved!")
            if final_screen_y < scroll_threshold:
                print(f"   • Doodler is at screen Y {final_screen_y:.1f}, below threshold {scroll_threshold}")
                print(f"   • Camera should have moved upward")
            elif final_screen_y > SCREEN_HEIGHT - scroll_threshold:
                print(f"   • Doodler is at screen Y {final_screen_y:.1f}, above bottom threshold {SCREEN_HEIGHT - scroll_threshold}")
                print(f"   • Camera should have moved downward")
        elif abs(doodler_travel - camera_travel) > 50:
            print(f"⚠️  ISSUE: Camera travel ({camera_travel:.1f}) doesn't match doodler travel ({doodler_travel:.1f})")
        else:
            print(f"✅ SUCCESS: Camera is following doodler properly")
        
        return camera_movements > 0
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_camera_behavior()
    sys.exit(0 if success else 1)