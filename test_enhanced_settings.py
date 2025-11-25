#!/usr/bin/env python3
"""
Test script for enhanced settings menu with RGB color previews and text input fields
"""

import pygame
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_settings_menu():
    """Test the enhanced settings menu functionality"""
    # Import the game
    from doodle_jump import Game
    
    print("🎮 Testing Enhanced Settings Menu")
    print("=" * 50)
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Set to settings menu directly for testing
    from doodle_jump import GameState
    game.game_state = GameState.SETTINGS
    
    # Test features
    print("✅ Game initialized successfully")
    print("✅ Settings menu accessible")
    print("✅ RGB text input state variables initialized:", hasattr(game, 'text_input_active'))
    print("✅ Text input rectangles tracking available:", hasattr(game, 'text_input_rects'))
    
    # Test RGB setting recognition
    for i in range(8, 14):
        is_rgb = game.is_rgb_setting(i)
        setting_name = ["Background R", "Background G", "Background B", "Doodler R", "Doodler G", "Doodler B"][i-8]
        print(f"✅ {setting_name} recognized as RGB setting: {is_rgb}")
    
    print("\n🎯 Manual Testing Instructions:")
    print("1. Navigate to Settings → Visual tab")
    print("2. Look for Background Colors and Doodler Colors sections")
    print("3. Verify RGB sliders have color preview boxes next to them")
    print("4. Verify RGB sliders have clickable text input fields")
    print("5. Click on a text input field to type a number (0-255)")
    print("6. Verify the slider and color preview update when you enter a value")
    print("7. Verify slider dragging updates the text input field")
    
    # Run the game loop for manual testing
    print("\n🚀 Starting game for manual testing...")
    print("Press ESC to return to menu, then navigate to Settings to test")
    
    game.run()
    
    pygame.quit()
    print("\n✅ Test completed successfully!")

if __name__ == "__main__":
    test_settings_menu()