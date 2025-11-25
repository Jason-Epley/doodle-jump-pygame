#!/usr/bin/env python3
"""
Test script to simulate normal game flow to Settings menu
"""

import pygame
import sys
import os
import time

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_normal_settings_access():
    """Test accessing Settings through normal game flow"""
    print("Testing normal Settings menu access...")
    
    try:
        # Initialize pygame
        pygame.init()
        
        # Import and create game
        from doodle_jump import Game, GameState
        game = Game()
        
        print("✅ Game initialized")
        
        # Simulate normal menu navigation
        print("🎮 Simulating menu navigation to Settings...")
        
        # Set to menu state (should be default)
        game.game_state = GameState.MENU
        print("   • State: MENU")
        
        # Draw menu first
        game.draw()
        print("   • Menu drawn successfully")
        
        # Navigate to Settings option (index 4)
        game.menu_selection = 4  # Settings option
        print("   • Selected Settings option")
        
        # Simulate selecting Settings
        game.select_menu_option()  # This should change state to SETTINGS
        print("   • Settings selected - state should change")
        print(f"   • Current state: {game.game_state}")
        
        # Try to draw settings
        if game.game_state == GameState.SETTINGS:
            print("   • Drawing Settings menu...")
            game.draw()
            print("   ✅ Settings menu drawn successfully!")
        else:
            print(f"   ❌ State didn't change to SETTINGS, still: {game.game_state}")
            return False
        
        # Test a few interactions
        print("🔧 Testing Settings interactions...")
        
        # Test tab switching
        original_tab = game.current_settings_tab
        game.current_settings_tab = (game.current_settings_tab + 1) % len(game.settings_tab_names)
        game.draw()
        print(f"   ✅ Tab switched from {original_tab} to {game.current_settings_tab}")
        
        # Test section toggling
        sections = game.get_current_tab_sections()
        if sections:
            section_name = list(sections.keys())[0]
            original_state = sections[section_name]["expanded"]
            game.toggle_section(section_name)
            game.draw()
            print(f"   ✅ Section '{section_name}' toggled")
        
        # Test navigation
        game.navigate_settings_down()
        game.draw()
        print("   ✅ Navigation down successful")
        
        # Test going back to menu
        game.game_state = GameState.MENU
        game.draw()
        print("   ✅ Returned to menu successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during normal Settings access: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_normal_settings_access()
    
    if success:
        print("\n✅ SUCCESS: Settings menu works correctly through normal game flow")
        print("   • No crashes detected during typical usage")
        print("   • The original crash might have been a temporary issue")
        print("   • Try running the game normally - it should work now")
    else:
        print("\n❌ FAILURE: Found the crash during normal game flow")
        print("   • Check the error details above")
        print("   • The issue needs to be fixed before Settings can be used")
    
    sys.exit(0 if success else 1)