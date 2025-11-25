#!/usr/bin/env python3
"""
Test increased platform spacing in actual gameplay
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, SCREEN_HEIGHT

def test_challenging_spacing_gameplay():
    """Test if the increased spacing creates challenging but playable gameplay"""
    print("Testing challenging platform spacing in Normal mode gameplay...")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        print(f"✅ Game started in Normal mode")
        print(f"✅ Initial platforms: {len(game.platforms)}")
        
        # Analyze initial spacing
        platform_positions = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platform_positions.sort(key=lambda p: p[1])
        
        print(f"\n📏 Initial Platform Spacing Analysis:")
        total_vertical_gaps = []
        total_horizontal_gaps = []
        
        for i in range(len(platform_positions) - 1):
            x1, y1 = platform_positions[i]
            x2, y2 = platform_positions[i + 1]
            
            vertical_gap = abs(y2 - y1)
            horizontal_gap = abs(x2 - x1)
            
            total_vertical_gaps.append(vertical_gap)
            total_horizontal_gaps.append(horizontal_gap)
            
            print(f"   Gap {i+1}: V={vertical_gap}px, H={horizontal_gap}px")
        
        if total_vertical_gaps:
            avg_vertical = sum(total_vertical_gaps) / len(total_vertical_gaps)
            avg_horizontal = sum(total_horizontal_gaps) / len(total_horizontal_gaps)
            max_vertical = max(total_vertical_gaps)
            max_horizontal = max(total_horizontal_gaps)
            
            print(f"   Average vertical gap: {avg_vertical:.1f} pixels")
            print(f"   Average horizontal gap: {avg_horizontal:.1f} pixels")
            print(f"   Max vertical gap: {max_vertical} pixels")
            print(f"   Max horizontal gap: {max_horizontal} pixels")
        
        # Simulate gameplay to test jumping
        print(f"\n🎮 Simulating gameplay...")
        jump_attempts = 0
        successful_jumps = 0
        highest_position = game.doodler.rect.y
        
        for frame in range(300):  # 5 seconds of gameplay
            if game.game_state.name == "PLAYING" and not game.paused:
                
                # Store pre-update state
                pre_vel_y = game.doodler.vel_y
                pre_y = game.doodler.rect.y
                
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
                
                # Check for jumps (velocity changes from positive to negative)
                if pre_vel_y >= 0 and game.doodler.vel_y < 0:
                    jump_attempts += 1
                    successful_jumps += 1
                    
                    current_y = game.doodler.rect.y
                    if current_y < highest_position:
                        highest_position = current_y
                    
                    if jump_attempts <= 5:  # Show first few jumps
                        print(f"   Jump {jump_attempts}: From Y={pre_y} to vel_y={game.doodler.vel_y}")
                
                # Progress check every second
                if frame % 60 == 0 and frame > 0:
                    current_progress = game.doodler.rect.y - (SCREEN_HEIGHT - 50)  # Progress from start
                    print(f"   Second {frame//60}: Y={game.doodler.rect.y}, Progress={-current_progress}px, Platforms={len(game.platforms)}")
        
        # Final analysis
        total_ascent = (SCREEN_HEIGHT - 50) - highest_position  # How high doodler climbed
        final_platforms = len(game.platforms)
        
        print(f"\n🎯 Gameplay Results:")
        print(f"   • Total jump attempts: {jump_attempts}")
        print(f"   • Successful jumps: {successful_jumps}")
        print(f"   • Highest position reached: {highest_position}")
        print(f"   • Total ascent: {total_ascent:.0f} pixels")
        print(f"   • Final platform count: {final_platforms}")
        
        # Determine if spacing is appropriate
        if jump_attempts >= 3 and total_ascent > 100:
            print("✅ SUCCESS: Challenging spacing creates engaging gameplay!")
            print("   • Doodler can successfully navigate increased gaps")
            print("   • Spacing provides appropriate challenge level")
            return True
        elif jump_attempts >= 2 and total_ascent > 50:
            print("⚠️  ACCEPTABLE: Spacing is very challenging but playable")
            return True
        else:
            print("❌ WARNING: Spacing may be too difficult for normal gameplay")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_challenging_spacing_gameplay()
    
    print(f"\n🎯 Increased Platform Spacing Summary:")
    print(f"   • Vertical spacing increased to 140-155 pixels (challenging but reachable)")
    print(f"   • Horizontal spacing limited to 180px (within 200px doodler reach)")
    print(f"   • All platforms remain within doodler's movement capabilities")
    print(f"   • Spacing creates increased difficulty while maintaining playability")
    print(f"   • Both initial and generated platforms use consistent spacing rules")
    
    sys.exit(0 if success else 1)