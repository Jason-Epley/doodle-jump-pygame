#!/usr/bin/env python3
"""
Debug RGB slider interaction issue
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_rgb_sliders():
    """Debug why RGB sliders aren't adjustable"""
    print("🎨 Debugging RGB slider interaction...")
    
    try:
        from doodle_jump import Game, GameState
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("✅ Game initialized")
        
        # Go to Settings menu
        game.game_state = GameState.SETTINGS
        
        # Switch to Visual tab where RGB sliders are
        visual_tab_index = game.settings_tab_names.index("Visual")
        game.current_settings_tab = visual_tab_index
        print(f"✅ Switched to Visual tab (index {visual_tab_index})")
        
        # Check current Visual tab structure
        visual_sections = game.get_current_tab_sections()
        print(f"\n📋 Visual tab sections:")
        for section_name, section_data in visual_sections.items():
            expanded = section_data.get("expanded", False)
            options = section_data.get("options", [])
            print(f"   {section_name}: expanded={expanded}, options={options}")
        
        # Check if RGB sections are expanded
        rgb_sections = ["Background Colors", "Doodler Colors"]
        for section in rgb_sections:
            if section in visual_sections:
                expanded = visual_sections[section]["expanded"]
                print(f"\n🎛️  Section '{section}': expanded = {expanded}")
                
                if not expanded:
                    print(f"   ⚠️  Expanding section '{section}' for testing...")
                    game.toggle_section(section)
        
        # Draw the settings menu to populate button rects
        game.draw()
        print("\n✅ Settings menu drawn")
        
        # Get visible options after potential expansions
        visible_options, option_to_section = game.get_visible_options()
        print(f"\n👁️  Visible options in Visual tab:")
        for i, option in enumerate(visible_options):
            section = option_to_section.get(option, "Unknown")
            original_index = game.get_option_index_from_name(option)
            print(f"   {i}: {option} (section: {section}, index: {original_index})")
        
        # Test RGB options specifically
        rgb_options = ["Background R", "Background G", "Background B", 
                      "Doodler R", "Doodler G", "Doodler B"]
        
        print(f"\n🔍 Testing RGB option activation:")
        for rgb_option in rgb_options:
            if rgb_option in visible_options:
                original_index = game.get_option_index_from_name(rgb_option)
                print(f"   ✅ {rgb_option}: mapped to index {original_index}")
                
                # Test activating this setting
                game.adjusting_setting = original_index
                print(f"      → Setting adjusting_setting = {original_index}")
                
                # Test adjustment
                old_value = None
                if rgb_option == "Background R":
                    old_value = game.settings.get("background_color_r", 128)
                elif rgb_option == "Background G":
                    old_value = game.settings.get("background_color_g", 128)
                elif rgb_option == "Background B":
                    old_value = game.settings.get("background_color_b", 255)
                elif rgb_option == "Doodler R":
                    old_value = game.settings.get("doodler_color_r", 0)
                elif rgb_option == "Doodler G":
                    old_value = game.settings.get("doodler_color_g", 128)
                elif rgb_option == "Doodler B":
                    old_value = game.settings.get("doodler_color_b", 255)
                
                print(f"      → Current value: {old_value}")
                
                # Test adjustment (simulate right arrow key)
                game.adjust_setting(1)  # Increase by 1
                
                # Check new value
                new_value = None
                if rgb_option == "Background R":
                    new_value = game.settings.get("background_color_r", 128)
                elif rgb_option == "Background G":
                    new_value = game.settings.get("background_color_g", 128)
                elif rgb_option == "Background B":
                    new_value = game.settings.get("background_color_b", 255)
                elif rgb_option == "Doodler R":
                    new_value = game.settings.get("doodler_color_r", 0)
                elif rgb_option == "Doodler G":
                    new_value = game.settings.get("doodler_color_g", 128)
                elif rgb_option == "Doodler B":
                    new_value = game.settings.get("doodler_color_b", 255)
                    
                print(f"      → New value: {new_value}")
                
                if new_value != old_value:
                    print(f"      ✅ Adjustment WORKS! ({old_value} → {new_value})")
                else:
                    print(f"      ❌ Adjustment FAILED! (value unchanged)")
                
                # Reset adjusting_setting
                game.adjusting_setting = None
                
            else:
                print(f"   ❌ {rgb_option}: NOT VISIBLE (section not expanded?)")
        
        # Test the key input handling for RGB sliders
        print(f"\n⌨️  Testing key input handling:")
        
        # Find a visible RGB option
        test_rgb_option = None
        for rgb_option in rgb_options:
            if rgb_option in visible_options:
                test_rgb_option = rgb_option
                break
        
        if test_rgb_option:
            # Navigate to the RGB option
            target_index = visible_options.index(test_rgb_option)
            game.current_option = target_index
            
            print(f"   → Navigated to option: {test_rgb_option} (index {target_index})")
            
            # Test activating it with Enter key
            original_index = game.get_option_index_from_name(test_rgb_option)
            print(f"   → Simulating ENTER key press on index {original_index}")
            
            # Simulate the option selection process
            game.select_settings_option()
            
            if game.adjusting_setting == original_index:
                print(f"   ✅ RGB option activated for adjustment!")
                
                # Test left/right key adjustment
                print(f"   → Testing LEFT/RIGHT key adjustment...")
                
                # Get initial value
                setting_key = None
                if test_rgb_option == "Background R":
                    setting_key = "background_color_r"
                elif test_rgb_option == "Background G":
                    setting_key = "background_color_g"
                elif test_rgb_option == "Background B":
                    setting_key = "background_color_b"
                elif test_rgb_option == "Doodler R":
                    setting_key = "doodler_color_r"
                elif test_rgb_option == "Doodler G":
                    setting_key = "doodler_color_g"
                elif test_rgb_option == "Doodler B":
                    setting_key = "doodler_color_b"
                
                if setting_key:
                    initial_value = game.settings[setting_key]
                    print(f"   → Initial {setting_key}: {initial_value}")
                    
                    # Simulate RIGHT arrow key
                    game.handle_settings_input(pygame.K_RIGHT)
                    new_value = game.settings[setting_key]
                    print(f"   → After RIGHT key: {new_value}")
                    
                    if new_value != initial_value:
                        print(f"   ✅ RIGHT key adjustment WORKS!")
                    else:
                        print(f"   ❌ RIGHT key adjustment FAILED!")
            else:
                print(f"   ❌ RGB option NOT activated (adjusting_setting = {game.adjusting_setting})")
        else:
            print(f"   ❌ No visible RGB options found for testing")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during RGB slider debug: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = debug_rgb_sliders()
    
    if success:
        print("\n🔬 RGB slider debugging completed.")
        print("   Check the output above to see where the issue is.")
    else:
        print("\n❌ RGB slider debugging failed - see errors above")
    
    sys.exit(0 if success else 1)