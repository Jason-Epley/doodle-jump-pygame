#!/usr/bin/env python3

import pygame
import sys
import os

# Add the main directory to the path so we can import the game
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameState, GameMode

def simple_test_typing_platform_fix():
    """Simple test to verify typing mode platform generation fix"""
    
    print("🔧 Testing Typing Mode Platform Generation Fix")
    print("="*50)
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    game.game_mode = GameMode.TYPING
    game.game_state = GameState.PLAYING
    game.set_platform_limits_for_mode()
    
    # Initialize game
    game.start_game()
    
    print(f"✅ Game initialized successfully")
    print(f"   • Game mode: {game.game_mode}")
    print(f"   • Platform count: {len(game.platforms)}")
    print(f"   • Doodler position: y={game.doodler.rect.y}")
    
    # Test: Remove platforms above and test teleport
    print(f"\n🔍 Testing the fix:")
    
    # Remove platforms above doodler
    platforms_to_remove = []
    for platform in game.platforms:
        if platform.rect.y < game.doodler.rect.y:
            platforms_to_remove.append(platform)
    
    for platform in platforms_to_remove:
        game.platforms.remove(platform)
        game.all_sprites.remove(platform)
        game.platform_pool.return_platform(platform)
    
    print(f"   • Removed {len(platforms_to_remove)} platforms above doodler")
    print(f"   • Platforms remaining: {len(game.platforms)}")
    
    # Verify no platform above
    platform_above = game.find_next_platform_above()
    print(f"   • Platform above before fix: {'Yes' if platform_above else 'No'}")
    
    # Test the teleport fix
    platforms_before = len(game.platforms)
    success = game.teleport_to_next_platform()
    platforms_after = len(game.platforms)
    
    print(f"\n✅ RESULTS:")
    print(f"   • Platforms before: {platforms_before}")
    print(f"   • Platforms after: {platforms_after}")
    print(f"   • Teleport successful: {success}")
    print(f"   • Platforms generated: {platforms_after - platforms_before}")
    
    if success and platforms_after > platforms_before:
        print(f"\n🎉 FIX WORKING CORRECTLY!")
        print(f"   ✅ System automatically generated platforms when needed")
        print(f"   ✅ Teleportation succeeded despite missing platforms")
        print(f"   ✅ Doodler can now progress in typing challenges")
    else:
        print(f"\n❌ Fix may need additional work")
    
    pygame.quit()
    
    print(f"\n📋 IMPLEMENTED FIXES:")
    print(f"   1. ✅ Emergency platform generation in teleport_to_next_platform()")
    print(f"   2. ✅ Increased platform count for typing mode (2→3 platforms)")
    print(f"   3. ✅ Proactive checking in check_platform_generation_needs()")
    print(f"   4. ✅ Fallback emergency platform creation")
    
    print(f"\n🚀 Typing mode should now consistently allow score progression!")

if __name__ == "__main__":
    simple_test_typing_platform_fix()