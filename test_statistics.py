#!/usr/bin/env python3
"""
Test script for the GameStatistics functionality
"""

import sys
import os
import json
import time

# Add the current directory to the path so we can import from doodle_jump.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the GameStatistics class
from doodle_jump import GameStatistics, PowerupType

def test_game_statistics():
    """Test the GameStatistics class"""
    print("Testing GameStatistics class...")
    
    # Create a new statistics instance
    stats = GameStatistics()
    
    # Test basic game statistics
    print("\n=== Testing Basic Game Stats ===")
    print("Initial stats:", stats.format_summary())
    
    # Record some games
    stats.record_game_start("normal")
    time.sleep(0.1)  # Small delay
    stats.record_game_end(1250, 0.1)
    
    stats.record_game_start("typing")
    time.sleep(0.1)
    stats.record_game_end(2100, 0.1)
    
    print("\nAfter recording 2 games:")
    print(stats.format_summary())
    
    # Test jump tracking
    print("\n=== Testing Jump Tracking ===")
    for i in range(25):
        stats.record_jump()
    
    # Test powerup tracking
    print("\n=== Testing Powerup Tracking ===") 
    stats.record_powerup_collected("rocket")
    stats.record_powerup_collected("magnet")
    stats.record_powerup_collected("shield")
    
    # Test typing challenges
    print("\n=== Testing Typing Challenges ===")
    for i in range(5):
        stats.record_typing_challenge_start()
        # Simulate successful typing challenge
        stats.record_typing_challenge_complete(1, 5, 2.5, True)
    
    # Simulate some failed challenges
    for i in range(2):
        stats.record_typing_challenge_start()
        stats.record_typing_challenge_complete(0, 3, 5.0, False)
    
    # Test achievements
    print("\n=== Testing Achievements ===")
    stats.achievements["first_game"] = True
    stats.achievements["reach_1000"] = True
    
    print("\nFinal stats:")
    print(stats.format_summary())
    
    # Test serialization
    print("\n=== Testing Serialization ===")
    stats_dict = stats.to_dict()
    print("Successfully converted to dict")
    
    # Create new instance and load from dict
    stats2 = GameStatistics()
    stats2.load_from_dict(stats_dict)
    
    print("Successfully loaded from dict")
    print("Loaded stats match:", stats.total_games_played == stats2.total_games_played)
    
    # Test JSON persistence 
    print("\n=== Testing JSON Persistence ===")
    test_file = "test_statistics.json"
    
    try:
        with open(test_file, 'w') as f:
            json.dump(stats.to_dict(), f, indent=4)
        print(f"Successfully saved to {test_file}")
        
        with open(test_file, 'r') as f:
            loaded_data = json.load(f)
            
        stats3 = GameStatistics()
        stats3.load_from_dict(loaded_data)
        print("Successfully loaded from JSON file")
        
        # Clean up test file
        os.remove(test_file)
        print("Test file cleaned up")
        
    except Exception as e:
        print(f"JSON test failed: {e}")
    
    print("\n🎉 All statistics tests completed!")

if __name__ == "__main__":
    test_game_statistics()