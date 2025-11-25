#!/usr/bin/env python3
"""
Diagnostic script to identify Settings menu crash
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_settings_crash():
    """Test each component of the settings menu to isolate the crash"""
    print("Testing Settings menu components to isolate crash...")
    
    try:
        # Initialize pygame
        pygame.init()
        pygame.display.set_mode((800, 600))
        
        print("✅ Pygame initialized")
        
        # Import and create game
        from doodle_jump import Game, GameState
        game = Game()
        print("✅ Game created")
        
        # Test settings structure access
        print("🔍 Testing settings structure access...")
        print(f"   • Tab names: {len(game.settings_tab_names)} tabs")
        print(f"   • Current tab: {game.current_settings_tab}")
        print(f"   • Current option: {game.current_option}")
        print(f"   • Current section: {game.current_section}")
        
        # Test helper methods
        print("🔍 Testing helper methods...")
        
        try:
            sections = game.get_current_tab_sections()
            print(f"   ✅ get_current_tab_sections() returned {len(sections)} sections")
        except Exception as e:
            print(f"   ❌ get_current_tab_sections() failed: {e}")
            return False
        
        try:
            visible_options, mapping = game.get_visible_options()
            print(f"   ✅ get_visible_options() returned {len(visible_options)} options")
        except Exception as e:
            print(f"   ❌ get_visible_options() failed: {e}")
            return False
        
        try:
            index = game.get_option_index_from_name("Master Volume")
            print(f"   ✅ get_option_index_from_name() returned {index}")
        except Exception as e:
            print(f"   ❌ get_option_index_from_name() failed: {e}")
            return False
        
        # Test drawing components
        print("🔍 Testing drawing components...")
        
        try:
            game.draw_settings_tabs()
            print("   ✅ draw_settings_tabs() completed")
        except Exception as e:
            print(f"   ❌ draw_settings_tabs() failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        try:
            game.draw_settings_sections()
            print("   ✅ draw_settings_sections() completed")
        except Exception as e:
            print(f"   ❌ draw_settings_sections() failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        try:
            game.draw_settings_instructions()
            print("   ✅ draw_settings_instructions() completed")
        except Exception as e:
            print(f"   ❌ draw_settings_instructions() failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Test full draw_settings method
        print("🔍 Testing full draw_settings() method...")
        try:
            game.draw_settings()
            print("   ✅ draw_settings() completed successfully")
        except Exception as e:
            print(f"   ❌ draw_settings() failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Test state change
        print("🔍 Testing game state change...")
        try:
            game.game_state = GameState.SETTINGS
            print("   ✅ State changed to SETTINGS")
        except Exception as e:
            print(f"   ❌ State change failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Test full game draw with settings
        print("🔍 Testing game draw() with SETTINGS state...")
        try:
            game.draw()
            print("   ✅ Game draw() with SETTINGS completed")
        except Exception as e:
            print(f"   ❌ Game draw() with SETTINGS failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("✅ All settings components working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Critical error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_settings_crash()
    
    if success:
        print("\n🎯 Diagnostic Result: No crash detected in individual components")
        print("   • The crash might be in a specific interaction or timing issue")
        print("   • Try running the game and accessing Settings through normal gameplay")
    else:
        print("\n❌ Diagnostic Result: Found the issue causing the crash")
        print("   • Check the error messages above for specific component failures")
    
    sys.exit(0 if success else 1)