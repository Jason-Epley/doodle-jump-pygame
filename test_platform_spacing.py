#!/usr/bin/env python3
"""
Test script to verify increased platform spacing is still reachable in Normal mode
"""

import pygame
import sys
import os
import math

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode, JUMP_POWER, GRAVITY, DOODLER_SPEED, SCREEN_WIDTH

def calculate_doodler_reach():
    """Calculate theoretical maximum reach of doodler"""
    # Vertical reach: Using kinematic equation v² = u² + 2as
    # At max height, v = 0, u = JUMP_POWER, a = GRAVITY
    # 0 = JUMP_POWER² + 2 * GRAVITY * max_height
    # max_height = -JUMP_POWER² / (2 * GRAVITY)
    max_vertical_reach = abs(JUMP_POWER * JUMP_POWER) / (2 * GRAVITY)
    
    # Horizontal reach: Time to reach max height and fall back
    # Time to reach max height: t = -JUMP_POWER / GRAVITY
    time_to_peak = abs(JUMP_POWER) / GRAVITY
    total_air_time = time_to_peak * 2  # Up and down
    
    max_horizontal_reach = DOODLER_SPEED * total_air_time
    
    return max_vertical_reach, max_horizontal_reach, total_air_time

def test_platform_spacing_reachability():
    """Test if increased platform spacing is still reachable"""
    print("Testing platform spacing reachability in Normal mode...")
    
    # Calculate theoretical reach
    max_vert, max_horiz, air_time = calculate_doodler_reach()
    print(f"📊 Doodler Reach Analysis:")
    print(f"   • Max vertical reach: {max_vert:.1f} pixels")
    print(f"   • Max horizontal reach: {max_horiz:.1f} pixels") 
    print(f"   • Total air time: {air_time:.1f} frames")
    print(f"   • Jump power: {JUMP_POWER}")
    print(f"   • Gravity: {GRAVITY}")
    print(f"   • Horizontal speed: {DOODLER_SPEED}")
    
    # Initialize pygame
    pygame.init()
    
    try:
        # Create game instance
        game = Game()
        
        # Start in Normal mode
        game.game_mode = GameMode.NORMAL
        game.start_game()
        
        print(f"\n✅ Game started in Normal mode")
        print(f"✅ Initial platforms: {len(game.platforms)}")
        
        # Analyze initial platform spacing
        platform_positions = [(p.rect.centerx, p.rect.y) for p in game.platforms]
        platform_positions.sort(key=lambda p: p[1])  # Sort by Y position
        
        print(f"\n📏 Initial Platform Analysis:")
        for i, (x, y) in enumerate(platform_positions):
            print(f"   Platform {i+1}: ({x}, {y})")
        
        # Check spacing between consecutive platforms
        spacing_analysis = []
        reachable_count = 0
        unreachable_count = 0
        
        for i in range(len(platform_positions) - 1):
            x1, y1 = platform_positions[i]
            x2, y2 = platform_positions[i + 1]
            
            vertical_gap = abs(y2 - y1)
            horizontal_gap = abs(x2 - x1)
            
            # Check if this gap is theoretically reachable
            vert_reachable = vertical_gap <= max_vert
            horiz_reachable = horizontal_gap <= max_horiz
            overall_reachable = vert_reachable and horiz_reachable
            
            if overall_reachable:
                reachable_count += 1
            else:
                unreachable_count += 1
            
            spacing_analysis.append({
                'from': (x1, y1),
                'to': (x2, y2),
                'vertical_gap': vertical_gap,
                'horizontal_gap': horizontal_gap,
                'reachable': overall_reachable,
                'vert_ok': vert_reachable,
                'horiz_ok': horiz_reachable
            })
            
            status = "✅ REACHABLE" if overall_reachable else "❌ UNREACHABLE"
            reason = ""
            if not vert_reachable:
                reason += f" (V:{vertical_gap:.0f}>{max_vert:.0f})"
            if not horiz_reachable:
                reason += f" (H:{horizontal_gap:.0f}>{max_horiz:.0f})"
            
            print(f"   Gap {i+1}: V={vertical_gap:.0f}px, H={horizontal_gap:.0f}px - {status}{reason}")
        
        # Generate some platforms and test their spacing
        print(f"\n🎮 Testing platform generation...")
        
        # Trigger platform generation
        original_count = len(game.platforms)
        game.generate_platforms_above()
        new_count = len(game.platforms)
        
        print(f"   Generated {new_count - original_count} new platforms")
        
        # Analyze new platforms
        if new_count > original_count:
            new_platforms = list(game.platforms)[-( new_count - original_count):]
            existing_platforms = list(game.platforms)[:(original_count)]
            
            print(f"   Analyzing spacing from existing to new platforms...")
            
            for new_plat in new_platforms:
                # Find closest existing platform
                min_distance = float('inf')
                closest_existing = None
                
                for existing_plat in existing_platforms:
                    vert_dist = abs(new_plat.rect.y - existing_plat.rect.y)
                    horiz_dist = abs(new_plat.rect.centerx - existing_plat.rect.centerx)
                    total_dist = math.sqrt(vert_dist**2 + horiz_dist**2)
                    
                    if total_dist < min_distance:
                        min_distance = total_dist
                        closest_existing = existing_plat
                
                if closest_existing:
                    v_gap = abs(new_plat.rect.y - closest_existing.rect.y)
                    h_gap = abs(new_plat.rect.centerx - closest_existing.rect.centerx)
                    
                    reachable = v_gap <= max_vert and h_gap <= max_horiz
                    status = "✅ REACHABLE" if reachable else "❌ TOO FAR"
                    
                    print(f"   New platform at ({new_plat.rect.centerx}, {new_plat.rect.y})")
                    print(f"     Gap: V={v_gap:.0f}px, H={h_gap:.0f}px - {status}")
        
        # Summary
        total_gaps = len(spacing_analysis)
        reachable_percentage = (reachable_count / total_gaps * 100) if total_gaps > 0 else 0
        
        print(f"\n🎯 Reachability Summary:")
        print(f"   • Total platform gaps analyzed: {total_gaps}")
        print(f"   • Reachable gaps: {reachable_count}")
        print(f"   • Unreachable gaps: {unreachable_count}")
        print(f"   • Reachability rate: {reachable_percentage:.1f}%")
        
        if reachable_percentage >= 80:
            print("✅ SUCCESS: Platform spacing is challenging but mostly reachable!")
            return True
        elif reachable_percentage >= 60:
            print("⚠️  ACCEPTABLE: Platform spacing is very challenging but somewhat reachable")
            return True
        else:
            print("❌ WARNING: Platform spacing may be too difficult - many gaps unreachable")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_platform_spacing_reachability()
    sys.exit(0 if success else 1)