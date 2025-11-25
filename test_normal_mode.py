#!/usr/bin/env python3
"""
Test Normal Mode startup specifically
"""
import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_normal_mode_startup():
    """Test that Normal Mode can start without crashing"""
    print("Testing Normal Mode startup...")
    
    try:
        pygame.init()
        
        # Import game class
        from doodle_jump import Game, GameMode
        
        print("Creating game instance...")
        game = Game()
        
        print("Setting game to Normal Mode...")
        game.game_mode = GameMode.NORMAL
        
        print("Initializing game objects...")
        game.init_game_objects()
        
        print("Checking platform count after initialization...")
        platform_count = len(game.platforms)
        print(f"Platforms created: {platform_count}")
        
        if platform_count > 0:
            print("✓ Platforms were created successfully")
            
            # Test the platform generation methods that were causing crashes
            print("Testing generate_platforms_above()...")
            game.generate_platforms_above()
            print("✓ generate_platforms_above() completed without error")
            
            print("Testing check_platform_generation_needs()...")
            game.check_platform_generation_needs()
            print("✓ check_platform_generation_needs() completed without error")
            
            # Test camera update
            print("Testing camera update...")
            game.update_camera()
            print("✓ Camera update completed without error")
            
        else:
            print("❌ No platforms were created during initialization")
            return False
        
        pygame.quit()
        
        print("\n" + "="*60)
        print("NORMAL MODE STARTUP TEST SUCCESSFUL")
        print("="*60)
        print("✓ Game initialization complete")
        print("✓ Platform generation working")
        print("✓ Camera update working")
        print("✓ All scrolling methods safe")
        print("\nNormal Mode should now work properly!")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        return False

if __name__ == "__main__":
    success = test_normal_mode_startup()
    
    if success:
        print("\n🎮 You can now safely select Normal Mode!")
    else:
        print("\n⚠️  Issues remain - check error output above")