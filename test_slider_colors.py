#!/usr/bin/env python3

"""
Quick test to verify slider color changes for volume controls.
Tests that volume sliders use WHITE while RGB sliders use their specific colors.
"""

import pygame
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import DoodleJump

def test_slider_colors():
    """Test that slider colors are correctly set"""
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = DoodleJump()
    
    # Test the get_slider_fill function for different sliders
    print("Testing slider fill colors:")
    
    # Test volume sliders (should be WHITE)
    volume_sliders = [0, 1, 2, 7]  # Master, SFX, Music, Scroll Speed
    for idx in volume_sliders:
        fill_width, fill_color = game.get_slider_fill(idx, 120)
        print(f"Slider {idx}: fill_color = {fill_color} (should be WHITE: {(255, 255, 255)})")
        assert fill_color == (255, 255, 255), f"Volume slider {idx} should have WHITE fill"
    
    # Test RGB sliders (should be their specific colors)
    rgb_tests = [
        (8, (255, 0, 0)),   # Background R - should be RED
        (9, (0, 255, 0)),   # Background G - should be GREEN  
        (10, (0, 0, 255))   # Background B - should be BLUE
    ]
    
    for idx, expected_color in rgb_tests:
        fill_width, fill_color = game.get_slider_fill(idx, 120)
        print(f"Slider {idx}: fill_color = {fill_color} (should be {expected_color})")
        assert fill_color == expected_color, f"RGB slider {idx} should have color {expected_color}"
    
    print("\n✅ All slider color tests passed!")
    print("Volume sliders (Master, SFX, Music, Scroll Speed) use WHITE")
    print("RGB sliders (Background R/G/B) use their specific colors")
    print("Handles will be WHITE for volume/scroll sliders, BLACK for RGB sliders")
    
    pygame.quit()

if __name__ == "__main__":
    test_slider_colors()