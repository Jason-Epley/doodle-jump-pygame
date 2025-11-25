#!/usr/bin/env python3
"""Debug script to analyze why platforms aren't appearing above in hard mode"""

import pygame
import sys
import os
import random
import math

# Add the game directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_platform_generation():
    """Test platform generation logic directly"""
    print("=== HARD MODE PLATFORM GENERATION DEBUG ===")
    
    # Test the actual generation conditions
    print("\nTesting generation trigger conditions...")
    
    # Simulate game state
    camera_y = -500  # Camera looking up
    screen_top = -camera_y  # = 500
    prediction_distance = 800
    
    # Test different highest platform positions
    test_positions = [400, 600, 800, 1000, 1200]
    
    for highest_platform_y in test_positions:
        should_generate = highest_platform_y > screen_top - prediction_distance
        threshold = screen_top - prediction_distance
        
        print(f"Highest platform Y: {highest_platform_y}")
        print(f"Screen top: {screen_top}")
        print(f"Threshold: {threshold}")
        print(f"Should generate: {should_generate}")
        print(f"Condition: {highest_platform_y} > {threshold} = {should_generate}")
        print("---")

if __name__ == "__main__":
    test_platform_generation()