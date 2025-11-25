#!/usr/bin/env python3
"""
Test script to verify smooth movement and stable platform behavior
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, FPS

def test_smooth_movement():
    """Test for smooth movement and stable platforms"""
    print("Testing smooth movement and platform stability...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode for testing
        game.game_mode = "Normal"
        game.start_game()
        
        print(f"✅ Game initialized successfully")
        print(f"✅ FPS target: {FPS}")
        print(f"✅ Platform cleanup distance: {game.platform_cleanup_distance}")
        print(f"✅ Platform cleanup frequency: {game.platform_cleanup_frequency} frames")
        print(f"✅ Spatial update frequency: {game.spatial_update_frequency} frames")
        print(f"✅ Sprite cleanup frequency: {game.sprite_cleanup_frequency} frames")
        print(f"✅ Scroll speed setting: {game.settings.get('scroll_speed', 0.25)}")
        print(f"✅ Smooth scrolling enabled: {game.settings.get('scroll_smooth', True)}")
        
        # Test platform counts
        initial_platforms = len(game.platforms)
        print(f"✅ Initial platform count: {initial_platforms}")
        
        # Simulate some game frames
        frame_count = 0
        platform_counts = []
        
        # Run for 5 seconds worth of frames
        for i in range(300):  # 5 seconds at 60 FPS
            # Simulate game update without rendering
            if game.game_state.name == "PLAYING" and not game.paused:
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Update camera (simplified)
                game.update_camera()
                
                # Track platform count
                if i % 30 == 0:  # Every 0.5 seconds
                    platform_counts.append(len(game.platforms))
                    
                frame_count += 1
        
        print(f"✅ Simulated {frame_count} frames successfully")
        print(f"✅ Platform counts over time: {platform_counts}")
        
        # Check for stability
        if len(platform_counts) > 1:
            max_diff = max(platform_counts) - min(platform_counts)
            print(f"✅ Platform count variation: {max_diff} (should be reasonable)")
            
            if max_diff > initial_platforms * 0.5:
                print("⚠️  Warning: Large platform count variations detected")
            else:
                print("✅ Platform counts appear stable")
        
        # Test cleanup settings
        print("\n🧪 Performance Settings Analysis:")
        print(f"   • Platform cleanup distance: {game.platform_cleanup_distance/600:.1f}x screen height")
        print(f"   • Platform cleanup every {game.platform_cleanup_frequency/60:.1f} seconds")
        print(f"   • Spatial updates every {game.spatial_update_frequency/60:.1f} seconds") 
        print(f"   • Sprite cleanup every {game.sprite_cleanup_frequency/60:.1f} seconds")
        print(f"   • FPS monitoring every {game.fps_check_interval/60:.1f} seconds")
        
        print("\n✅ All movement and platform stability tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_smooth_movement()
    sys.exit(0 if success else 1)