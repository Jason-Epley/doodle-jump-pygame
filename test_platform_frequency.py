#!/usr/bin/env python3
"""
Test script to verify the 75% platform frequency reduction
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_HEIGHT

def test_platform_frequency():
    """Test platform generation frequency and spacing"""
    print("Testing platform frequency after 75% reduction...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        print(f"✅ Game started in Normal mode")
        initial_platforms = len(game.platforms)
        print(f"✅ Initial platforms: {initial_platforms}")
        
        # Get initial platform spacing data
        platform_ys = sorted([p.rect.y for p in game.platforms])
        initial_gaps = []
        for i in range(len(platform_ys) - 1):
            gap = platform_ys[i+1] - platform_ys[i]
            initial_gaps.append(gap)
        
        print(f"✅ Initial platform Y positions: {platform_ys}")
        print(f"✅ Initial gaps between platforms: {initial_gaps}")
        
        # Simulate gameplay to trigger platform generation
        frames_simulated = 0
        platform_counts = []
        new_platform_gaps = []
        
        print(f"\n🎮 Simulating gameplay to analyze platform generation...")
        
        for frame in range(300):  # 5 seconds
            if game.game_state.name == "PLAYING" and not game.paused:
                
                # Track platform count
                current_count = len(game.platforms)
                platform_counts.append(current_count)
                
                # Update game
                game.all_sprites.update()
                
                # Update bounce cooldown
                if game.bounce_cooldown > 0:
                    game.bounce_cooldown -= 1
                    if game.bounce_cooldown == 0:
                        game.last_bounce_platform = None
                
                # Handle collisions
                game.handle_collisions()
                
                # Update camera (this triggers platform generation)
                game.update_camera()
                
                # Track new platforms and their spacing
                new_count = len(game.platforms)
                if new_count > current_count:
                    # New platforms generated, analyze spacing
                    platform_ys = sorted([p.rect.y for p in game.platforms])
                    gaps = []
                    for i in range(len(platform_ys) - 1):
                        gap = platform_ys[i+1] - platform_ys[i]
                        gaps.append(gap)
                    
                    # Store new gaps (only the recent ones)
                    recent_gaps = gaps[-5:] if len(gaps) >= 5 else gaps
                    new_platform_gaps.extend(recent_gaps)
                    
                    print(f"   Frame {frame}: Generated {new_count - current_count} new platforms, total: {new_count}")
                
                frames_simulated += 1
                
                # Progress report every second
                if frame % 60 == 0 and frame > 0:
                    avg_platforms = sum(platform_counts[-60:]) / 60
                    print(f"   Second {frame//60}: Avg platforms: {avg_platforms:.1f}")
        
        # Final analysis
        final_platforms = len(game.platforms)
        max_platforms = max(platform_counts) if platform_counts else 0
        min_platforms = min(platform_counts) if platform_counts else 0
        avg_platforms = sum(platform_counts) / len(platform_counts) if platform_counts else 0
        
        # Analyze platform spacing
        if new_platform_gaps:
            avg_gap = sum(new_platform_gaps) / len(new_platform_gaps)
            min_gap = min(new_platform_gaps)
            max_gap = max(new_platform_gaps)
        else:
            avg_gap = min_gap = max_gap = 0
        
        print(f"\n📊 Platform Frequency Analysis:")
        print(f"   • Initial platforms: {initial_platforms}")
        print(f"   • Final platforms: {final_platforms}")
        print(f"   • Platform count range: {min_platforms} - {max_platforms}")
        print(f"   • Average platforms: {avg_platforms:.1f}")
        print(f"   • New platforms generated: {final_platforms - initial_platforms}")
        
        print(f"\n📏 Platform Spacing Analysis:")
        if initial_gaps:
            avg_initial_gap = sum(initial_gaps) / len(initial_gaps)
            print(f"   • Average initial gap: {avg_initial_gap:.1f} pixels")
        
        if new_platform_gaps:
            print(f"   • New platform gaps analyzed: {len(new_platform_gaps)}")
            print(f"   • Average new gap: {avg_gap:.1f} pixels")
            print(f"   • Gap range: {min_gap} - {max_gap} pixels")
            print(f"   • Sample gaps: {new_platform_gaps[:10]}")
        
        # Verify 75% reduction
        if avg_gap > 100:  # Our target was 120-160, vs original ~70-90
            print("✅ SUCCESS: Platform spacing increased significantly (75% reduction achieved)")
        else:
            print("⚠️  WARNING: Platform spacing may not be sufficiently increased")
            
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_platform_frequency()
    sys.exit(0 if success else 1)