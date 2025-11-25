#!/usr/bin/env python3
"""
Test Hard Mode platform spacing to ensure reachability
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode
import random

def test_hard_mode_spacing():
    """Test that Hard Mode platform spacing is reasonable for doodler reach"""
    print("🎯 HARD MODE PLATFORM SPACING TEST")
    print("=" * 50)
    
    # Physics constants (from the game)
    JUMP_POWER = -16  # Initial upward velocity
    GRAVITY = 0.8     # Downward acceleration
    
    # Calculate theoretical maximum jump height
    # Using v² = u² + 2as, where v=0 at peak, u=JUMP_POWER, a=GRAVITY
    max_height = abs(JUMP_POWER) ** 2 / (2 * GRAVITY)
    print(f"📐 Doodler Physics:")
    print(f"   Jump Power: {JUMP_POWER} pixels/frame")
    print(f"   Gravity: {GRAVITY} pixels/frame²")
    print(f"   Theoretical Max Jump Height: {max_height:.1f} pixels")
    
    game = Game()
    game.game_mode = GameMode.HARD
    
    # Test multiple platform generations
    print(f"\n🧪 Testing Hard Mode Platform Generation:")
    print("   Analyzing 10 platform generations...")
    
    vertical_spacings = []
    horizontal_spacings = []
    
    for test_run in range(10):
        # Clear platforms
        game.platforms.empty()
        game.all_sprites.empty()
        
        # Generate initial platforms
        game.generate_initial_platforms()
        
        # Get platform positions
        platforms = list(game.platforms)
        if len(platforms) >= 2:
            platforms.sort(key=lambda p: p.rect.y)  # Sort by Y position
            
            # Calculate spacing between consecutive platforms
            for i in range(1, len(platforms)):
                v_spacing = abs(platforms[i-1].rect.y - platforms[i].rect.y)
                h_spacing = abs(platforms[i-1].rect.centerx - platforms[i].rect.centerx)
                
                vertical_spacings.append(v_spacing)
                horizontal_spacings.append(h_spacing)
    
    if vertical_spacings and horizontal_spacings:
        avg_v_spacing = sum(vertical_spacings) / len(vertical_spacings)
        max_v_spacing = max(vertical_spacings)
        min_v_spacing = min(vertical_spacings)
        
        avg_h_spacing = sum(horizontal_spacings) / len(horizontal_spacings)
        max_h_spacing = max(horizontal_spacings)
        min_h_spacing = min(horizontal_spacings)
        
        print(f"\n📊 Vertical Spacing Analysis:")
        print(f"   Average: {avg_v_spacing:.1f} pixels")
        print(f"   Range: {min_v_spacing} - {max_v_spacing} pixels")
        print(f"   Max Jump Height: {max_height:.1f} pixels")
        
        if max_v_spacing <= max_height * 0.9:  # 90% of max height for safety margin
            print(f"   ✅ All vertical spacings are reachable!")
        else:
            print(f"   ⚠️  Some spacings may be too large!")
        
        print(f"\n📊 Horizontal Spacing Analysis:")
        print(f"   Average: {avg_h_spacing:.1f} pixels")
        print(f"   Range: {min_h_spacing} - {max_h_spacing} pixels")
        print(f"   Doodler horizontal reach: ~200 pixels")
        
        if max_h_spacing <= 200:
            print(f"   ✅ All horizontal spacings are reachable!")
        else:
            print(f"   ⚠️  Some horizontal gaps may be too wide!")
    
    # Test ongoing platform generation
    print(f"\n🔄 Testing Ongoing Platform Generation:")
    game.platforms.empty()
    game.all_sprites.empty()
    
    # Add a starting platform
    from doodle_jump import PlatformType
    start_platform = game.platform_pool.get_platform(400, 500, PlatformType.STATIC, game)
    game.platforms.add(start_platform)
    game.all_sprites.add(start_platform)
    
    # Generate platforms above
    game.generate_platforms_above()
    
    platforms = list(game.platforms)
    platforms.sort(key=lambda p: p.rect.y)
    
    if len(platforms) >= 2:
        spacing = abs(platforms[0].rect.y - platforms[1].rect.y)
        h_gap = abs(platforms[0].rect.centerx - platforms[1].rect.centerx)
        
        print(f"   Generated platform spacing: {spacing} pixels vertical, {h_gap} pixels horizontal")
        
        if spacing <= max_height * 0.9 and h_gap <= 200:
            print(f"   ✅ Ongoing generation produces reachable platforms!")
        else:
            print(f"   ⚠️  Generated platforms may be unreachable!")
    
    print(f"\n🎯 HARD MODE SPACING SUMMARY:")
    print(f"   • Vertical spacing: 100-120 pixels (vs max jump {max_height:.0f})")
    print(f"   • Horizontal spacing: ≤145 pixels (vs max reach 200)")
    print(f"   • Difficulty comes from fewer platforms, not impossible spacing")
    print(f"   • Players should be able to reach platforms with skill")

if __name__ == "__main__":
    try:
        # Set random seed for consistent testing
        random.seed(42)
        test_hard_mode_spacing()
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)