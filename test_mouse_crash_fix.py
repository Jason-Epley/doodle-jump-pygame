#!/usr/bin/env python3
"""
Test the specific mouse motion crash fix for Settings menu
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_mouse_crash_fix():
    """Test that mouse motion in Settings menu no longer crashes"""
    print("Testing Settings menu mouse crash fix...")
    
    try:
        from doodle_jump import Game, GameState
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("✅ Game initialized")
        
        # Go to Settings menu
        game.game_state = GameState.SETTINGS
        print("✅ Switched to Settings state")
        
        # Draw the settings menu to populate button rects
        game.draw()
        print("✅ Settings menu drawn")
        
        # Check what's in settings_button_rects
        print(f"🔍 Settings button rects: {len(game.settings_button_rects)} items")
        for i, item in enumerate(game.settings_button_rects[:3]):  # Show first 3
            item_type = type(item).__name__
            print(f"   Item {i}: {item_type}")
            if isinstance(item, tuple):
                print(f"      Tuple contents: rect={type(item[0]).__name__}, index={item[1]}")
        
        # Test mouse motion handling with various positions
        test_positions = [(100, 100), (400, 200), (600, 300), (50, 500)]
        
        print("🖱️  Testing mouse motion at various positions...")
        for pos in test_positions:
            try:
                game.handle_mouse_motion(pos)
                print(f"   ✅ Position {pos}: OK")
            except Exception as e:
                print(f"   ❌ Position {pos}: CRASHED - {e}")
                return False
        
        # Test mouse clicks
        print("🖱️  Testing mouse clicks...")
        for pos in test_positions:
            try:
                game.handle_settings_mouse_click(pos)
                print(f"   ✅ Click {pos}: OK")
            except Exception as e:
                print(f"   ❌ Click {pos}: CRASHED - {e}")
                return False
        
        # Test edge cases
        print("🔧 Testing edge cases...")
        
        # Empty button rects
        backup_rects = game.settings_button_rects
        game.settings_button_rects = []
        
        try:
            game.handle_mouse_motion((200, 200))
            print("   ✅ Empty rects: OK")
        except Exception as e:
            print(f"   ❌ Empty rects: CRASHED - {e}")
            return False
        
        # Corrupted button rects
        game.settings_button_rects = ["not_a_rect", None, 123]
        
        try:
            game.handle_mouse_motion((200, 200))
            print("   ✅ Corrupted rects: OK")
        except Exception as e:
            print(f"   ❌ Corrupted rects: CRASHED - {e}")
            return False
        
        # Restore original rects
        game.settings_button_rects = backup_rects
        
        # Test navigation after mouse interaction
        print("🎯 Testing navigation after mouse fixes...")
        try:
            game.navigate_settings_down()
            game.navigate_settings_up()
            game.handle_mouse_motion((300, 250))
            print("   ✅ Navigation with mouse: OK")
        except Exception as e:
            print(f"   ❌ Navigation with mouse: CRASHED - {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Critical error during mouse crash test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_mouse_crash_fix()
    
    if success:
        print("\n✅ SUCCESS: Mouse crash in Settings menu is FIXED!")
        print("   • Mouse motion handling now works correctly")
        print("   • Added support for both tuple and rect formats")
        print("   • Added error handling for corrupted data")
        print("   • All mouse interactions work safely")
        print("\n🎮 The Settings menu should now work without any crashes!")
        print("   Try running the game and moving your mouse over the Settings menu.")
    else:
        print("\n❌ FAILURE: Mouse crash still exists")
        print("   • Check the error messages above for details")
        print("   • Additional fixes may be needed")
    
    sys.exit(0 if success else 1)