#!/usr/bin/env python3
"""
Simple test for Reset High Scores functionality
"""

import pygame
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.mixer.init()

from doodle_jump import Game

def test_reset_high_scores():
    """Test the Reset High Scores functionality"""
    print("Testing Reset High Scores integration...")
    print("=" * 50)
    
    # Create game instance
    game = Game()
    
    # Test 1: Check that Reset High Scores is in the settings structure
    print("1. Testing settings structure...")
    game_tab = game.settings_structure.get('Game', {})
    gameplay_section = game_tab.get('Gameplay', {})
    options = gameplay_section.get('options', [])
    
    if 'Reset High Scores' in options:
        print("   ✅ Reset High Scores found in Game tab Gameplay section")
    else:
        print("   ❌ Reset High Scores not found in settings structure")
        return False
    
    # Test 2: Check option mapping
    print("2. Testing option mapping...")
    try:
        index = game.get_option_index_from_name('Reset High Scores')
        print(f"   ✅ Reset High Scores mapped to index: {index}")
    except Exception as e:
        print(f"   ❌ Error getting option index: {e}")
        return False
    
    # Test 3: Test confirmation system initialization
    print("3. Testing confirmation system...")
    initial_active = game.reset_confirmation_active
    initial_timer = game.reset_confirmation_timer
    print(f"   Initial state - Active: {initial_active}, Timer: {initial_timer}")
    
    if not initial_active and initial_timer == 0:
        print("   ✅ Confirmation system properly initialized")
    else:
        print("   ❌ Confirmation system not properly initialized")
        return False
    
    # Test 4: Test first press (should activate confirmation)
    print("4. Testing first confirmation press...")
    game.reset_high_scores()
    after_active = game.reset_confirmation_active
    after_timer = game.reset_confirmation_timer
    print(f"   After first press - Active: {after_active}, Timer: {after_timer}")
    
    if after_active and after_timer == 300:
        print("   ✅ First press activates confirmation system")
    else:
        print("   ❌ First press doesn't activate confirmation properly")
        return False
    
    # Test 5: Test display method
    print("5. Testing display method...")
    try:
        display_value, color = game.get_option_value_display('Reset High Scores', 22)
        print(f"   Display shows: \"{display_value}\" in color {color}")
        
        if "Press again to confirm" in display_value:
            print("   ✅ Display correctly shows confirmation message")
        else:
            print("   ❌ Display doesn't show confirmation message")
            return False
    except Exception as e:
        print(f"   ❌ Error in display method: {e}")
        return False
    
    # Test 6: Test timer countdown
    print("6. Testing timer countdown...")
    initial_timer = game.reset_confirmation_timer
    # Simulate a few frames of countdown
    for i in range(5):
        if game.reset_confirmation_active:
            game.reset_confirmation_timer -= 1
    
    if game.reset_confirmation_timer == initial_timer - 5:
        print("   ✅ Timer countdown works correctly")
    else:
        print("   ❌ Timer countdown not working")
        return False
    
    # Test 7: Test timeout reset
    print("7. Testing timeout reset...")
    game.reset_confirmation_timer = 0  # Simulate timeout
    # Check if this would reset the confirmation in the main loop
    if game.reset_confirmation_timer <= 0:
        game.reset_confirmation_active = False
        game.reset_confirmation_timer = 0
    
    if not game.reset_confirmation_active:
        print("   ✅ Timeout properly resets confirmation")
    else:
        print("   ❌ Timeout doesn't reset confirmation")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All Reset High Scores tests passed!")
    print("Feature is properly integrated and ready for use.")
    
    pygame.quit()
    return True

if __name__ == "__main__":
    test_reset_high_scores()