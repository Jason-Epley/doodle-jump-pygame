#!/usr/bin/env python3
"""
Quick test to verify the new gameplay settings appear in the UI
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gameplay_settings_ui():
    """Test that new gameplay settings appear in the Settings menu"""
    print("🎛️  Testing gameplay settings UI...")
    
    try:
        from doodle_jump import Game, GameState
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("✅ Game initialized")
        
        # Go to Settings menu
        game.game_state = GameState.SETTINGS
        
        # Switch to Game tab (index 3)
        game.current_settings_tab = 3
        game.draw()
        
        print(f"✅ Switched to Game tab")
        
        # Get Game tab sections
        game_sections = game.get_current_tab_sections()
        print(f"\n📋 Game tab sections:")
        for section_name, section_data in game_sections.items():
            expanded = section_data.get("expanded", False)
            options = section_data.get("options", [])
            print(f"   {section_name}: expanded={expanded}, options={options}")
        
        # Check that Gameplay section exists
        if "Gameplay" in game_sections:
            gameplay_section = game_sections["Gameplay"]
            gameplay_options = gameplay_section.get("options", [])
            
            print(f"\n🎮 Gameplay section options: {gameplay_options}")
            
            # Check for our new options
            expected_options = ["Immediate Death", "Safety Net"]
            for option in expected_options:
                if option in gameplay_options:
                    print(f"   ✅ Found option: {option}")
                else:
                    print(f"   ❌ Missing option: {option}")
                    return False
        else:
            print(f"❌ Gameplay section not found in Game tab")
            return False
        
        # Get visible options
        visible_options, option_to_section = game.get_visible_options()
        print(f"\n👁️  Visible options in Game tab:")
        
        gameplay_visible = []
        for i, option in enumerate(visible_options):
            section = option_to_section.get(option, "Unknown")
            original_index = game.get_option_index_from_name(option)
            print(f"   {i}: {option} (section: {section}, index: {original_index})")
            
            if option in ["Immediate Death", "Safety Net"]:
                gameplay_visible.append(option)
        
        if len(gameplay_visible) == 2:
            print(f"✅ Both gameplay options are visible: {gameplay_visible}")
        else:
            print(f"❌ Not all gameplay options are visible: {gameplay_visible}")
            return False
        
        # Test option value display
        print(f"\n📊 Testing option value display:")
        
        for option in ["Immediate Death", "Safety Net"]:
            original_index = game.get_option_index_from_name(option)
            value_text, value_color = game.get_option_value_display(option, original_index)
            
            setting_key = "immediate_death" if option == "Immediate Death" else "safety_net_enabled"
            actual_value = game.settings[setting_key]
            
            print(f"   {option}: display='{value_text}', actual={actual_value}")
            
            expected_display = "ON" if actual_value else "OFF"
            if value_text == expected_display:
                print(f"      ✅ Display matches setting")
            else:
                print(f"      ❌ Display mismatch: expected '{expected_display}', got '{value_text}'")
                return False
        
        # Test toggling the settings
        print(f"\n🔄 Testing option toggling:")
        
        for option in ["Immediate Death", "Safety Net"]:
            original_index = game.get_option_index_from_name(option)
            setting_key = "immediate_death" if option == "Immediate Death" else "safety_net_enabled"
            
            initial_value = game.settings[setting_key]
            print(f"   {option}: initial value = {initial_value}")
            
            # Find the option in visible options and set current_option
            if option in visible_options:
                game.current_option = visible_options.index(option)
                
                # Trigger the toggle
                game.select_tabbed_setting_option()
                
                new_value = game.settings[setting_key]
                print(f"   {option}: new value = {new_value}")
                
                if new_value != initial_value:
                    print(f"      ✅ Toggle worked!")
                else:
                    print(f"      ❌ Toggle failed!")
                    return False
                
                # Toggle back
                game.select_tabbed_setting_option()
                final_value = game.settings[setting_key]
                
                if final_value == initial_value:
                    print(f"      ✅ Toggle back worked!")
                else:
                    print(f"      ❌ Toggle back failed!")
                    return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error during gameplay settings UI test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_gameplay_settings_ui()
    
    if success:
        print("\n🎉 GAMEPLAY SETTINGS UI TEST: SUCCESS!")
        print("")
        print("✅ UI INTEGRATION VERIFIED:")
        print("   • Gameplay section appears in Game tab")
        print("   • Immediate Death and Safety Net options are visible")
        print("   • Options show correct ON/OFF status")
        print("   • Toggle functionality works correctly")
        print("   • Settings persist between toggles")
        print("")
        print("🎮 USER INSTRUCTIONS:")
        print("   1. Run the game: python doodle_jump.py")
        print("   2. Go to Settings menu")
        print("   3. Press TAB to switch to Game tab")
        print("   4. Find 'Gameplay' section (should be expanded)")
        print("   5. Navigate to 'Immediate Death' or 'Safety Net'")
        print("   6. Press ENTER to toggle ON/OFF")
        print("   7. Settings save automatically!")
        print("")
        print("💀 DEATH MODES NOW AVAILABLE:")
        print("   • Classic Mode: Immediate Death ON, Safety Net OFF")
        print("   • Forgiving Mode: Immediate Death OFF, Safety Net ON") 
        print("   • Custom: Mix and match to your preference!")
    else:
        print("\n❌ Gameplay settings UI test failed - see errors above")
    
    sys.exit(0 if success else 1)