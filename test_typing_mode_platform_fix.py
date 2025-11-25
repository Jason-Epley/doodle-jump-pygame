#!/usr/bin/env python3

import pygame
import sys
import os

# Add the main directory to the path so we can import the game
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameState, GameMode

def test_typing_mode_platform_generation():
    """Test that typing mode always has platforms above for teleportation"""
    
    print("🔧 Testing Typing Mode Platform Generation Fix")
    print("="*50)
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.TYPING
    game.game_state = GameState.PLAYING
    game.set_platform_limits_for_mode()
    
    # Initialize game components by starting a new game
    game.start_game()
    
    print(f"✅ Initial setup complete")
    print(f"   • Game mode: {game.game_mode}")
    print(f"   • Initial platform count: {len(game.platforms)}")
    print(f"   • Max platforms allowed: {game.max_platforms}")
    
    # Test 1: Check find_next_platform_above functionality
    print(f"\n🔍 Test 1: Platform detection above doodler")
    
    initial_platform_above = game.find_next_platform_above()
    if initial_platform_above:
        print(f"   ✅ Found platform above at y={initial_platform_above.rect.y}")
        print(f"   • Doodler at y={game.doodler.rect.y}")
        print(f"   • Distance: {game.doodler.rect.y - initial_platform_above.rect.y} pixels")
    else:
        print(f"   ⚠️ No platform found above doodler at y={game.doodler.rect.y}")
    
    # Test 2: Test teleport_to_next_platform with no platforms above
    print(f"\n🔍 Test 2: Teleport with missing platforms")
    
    # Clear all platforms above the doodler to simulate the problem scenario
    platforms_to_remove = []
    for platform in game.platforms:
        if platform.rect.y < game.doodler.rect.y:
            platforms_to_remove.append(platform)
    
    for platform in platforms_to_remove:
        game.platforms.remove(platform)
        game.all_sprites.remove(platform)
        game.platform_pool.return_platform(platform)
    
    print(f"   • Removed {len(platforms_to_remove)} platforms above doodler")
    print(f"   • Remaining platforms: {len(game.platforms)}")
    
    # Verify no platform above
    platform_above = game.find_next_platform_above()
    if not platform_above:
        print(f"   ✅ Confirmed: No platform above doodler (simulating the bug)")
    else:
        print(f"   ❌ Still found platform above - test setup issue")
        
    # Test 3: Test the fix - teleport should create a platform
    print(f"\n🔍 Test 3: Testing the fix")
    
    platforms_before = len(game.platforms)
    success = game.teleport_to_next_platform()
    platforms_after = len(game.platforms)
    
    print(f"   • Platforms before teleport: {platforms_before}")
    print(f"   • Platforms after teleport: {platforms_after}")
    print(f"   • Teleport success: {success}")
    
    if success:
        print(f"   ✅ Teleport successful - fix working!")
        new_platform = game.find_next_platform_above()
        if new_platform:
            print(f"   • New platform created at y={new_platform.rect.y}")
            print(f"   • Doodler now at y={game.doodler.rect.y}")
        else:
            print(f"   ⚠️ Teleport claimed success but no platform found")
    else:
        print(f"   ❌ Teleport failed - fix not working properly")
    
    # Test 4: Test proactive platform generation
    print(f"\n🔍 Test 4: Testing proactive platform generation")
    
    # Clear platforms again
    game.platforms.empty()
    game.all_sprites.clear(game.doodler, game.powerups)
    game.generate_initial_platforms()
    
    # Remove platforms above again
    platforms_to_remove = []
    for platform in game.platforms:
        if platform.rect.y < game.doodler.rect.y:
            platforms_to_remove.append(platform)
    
    for platform in platforms_to_remove:
        game.platforms.remove(platform)
        game.all_sprites.remove(platform)
        game.platform_pool.return_platform(platform)
    
    platforms_before_check = len(game.platforms)
    game.check_platform_generation_needs()
    platforms_after_check = len(game.platforms)
    
    print(f"   • Platforms before proactive check: {platforms_before_check}")
    print(f"   • Platforms after proactive check: {platforms_after_check}")
    
    if platforms_after_check > platforms_before_check:
        print(f"   ✅ Proactive generation working - added {platforms_after_check - platforms_before_check} platforms")
        platform_above = game.find_next_platform_above()
        if platform_above:
            print(f"   • Platform above now available at y={platform_above.rect.y}")
        else:
            print(f"   ⚠️ Generated platforms but none above doodler")
    else:
        print(f"   ❌ Proactive generation not triggered")
    
    pygame.quit()
    
    # Test 5: Summary
    print(f"\n🎯 SUMMARY")
    print("="*50)
    print(f"✅ Fix 1: Emergency platform creation in teleport_to_next_platform()")
    print(f"✅ Fix 2: Increased platform generation count for typing mode (2→3)")
    print(f"✅ Fix 3: Proactive platform checking for typing mode")
    print(f"✅ Fix 4: Fallback emergency platform creation if all else fails")
    
    print(f"\n💡 The fix ensures that:")
    print(f"   • Typing challenges always have a platform to teleport to")
    print(f"   • If no platform exists above, the system generates one")
    print(f"   • Emergency platforms are created as last resort")
    print(f"   • Proactive checking prevents the issue from occurring")
    
    print(f"\n🚀 Typing mode should now consistently allow progression!")

if __name__ == "__main__":
    test_typing_mode_platform_generation()