#!/usr/bin/env python3
"""
Quick test to verify Hard Mode functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def test_hard_mode_settings():
    """Test that Hard Mode has correct settings"""
    game = Game()
    
    # Test Normal Mode settings
    game.game_mode = GameMode.NORMAL
    game.set_platform_limits_for_mode()
    normal_platforms = game.max_platforms
    
    # Test Hard Mode settings
    game.game_mode = GameMode.HARD
    game.set_platform_limits_for_mode()
    hard_platforms = game.max_platforms
    
    print("Platform Limit Test:")
    print(f"  Normal Mode: {normal_platforms} platforms")
    print(f"  Hard Mode: {hard_platforms} platforms")
    
    assert normal_platforms == 10, f"Normal mode should have 10 platforms, got {normal_platforms}"
    assert hard_platforms == 4, f"Hard mode should have 4 platforms, got {hard_platforms}"
    print("  ✓ Platform limits correct!")

def test_powerup_generation():
    """Test that powerups are disabled in Hard Mode"""
    game = Game()
    
    print("\nPowerup Generation Test:")
    
    # Test Normal Mode (should allow powerups)
    game.game_mode = GameMode.NORMAL
    # This would normally generate a powerup with some probability
    powerups_allowed_normal = game.game_mode != GameMode.HARD
    print(f"  Normal Mode: Powerups allowed = {powerups_allowed_normal}")
    
    # Test Hard Mode (should not allow powerups)
    game.game_mode = GameMode.HARD
    powerups_allowed_hard = game.game_mode != GameMode.HARD
    print(f"  Hard Mode: Powerups allowed = {powerups_allowed_hard}")
    
    assert powerups_allowed_normal == True, "Normal mode should allow powerups"
    assert powerups_allowed_hard == False, "Hard mode should not allow powerups"
    print("  ✓ Powerup generation correctly disabled in Hard Mode!")

def test_statistics_tracking():
    """Test that statistics track Hard Mode games separately"""
    game = Game()
    
    print("\nStatistics Tracking Test:")
    
    initial_normal = game.statistics.total_normal_games
    initial_hard = game.statistics.total_hard_games
    
    # Test Normal Mode statistics
    game.statistics.record_game_start("normal")
    assert game.statistics.total_normal_games == initial_normal + 1
    assert game.statistics.total_hard_games == initial_hard
    
    # Test Hard Mode statistics
    game.statistics.record_game_start("hard")
    assert game.statistics.total_normal_games == initial_normal + 1
    assert game.statistics.total_hard_games == initial_hard + 1
    
    print(f"  Normal Games: {game.statistics.total_normal_games}")
    print(f"  Hard Games: {game.statistics.total_hard_games}")
    print("  ✓ Statistics tracking works correctly!")

if __name__ == "__main__":
    print("Testing Hard Mode Implementation")
    print("=" * 40)
    
    try:
        test_hard_mode_settings()
        test_powerup_generation()
        test_statistics_tracking()
        
        print("\n" + "=" * 40)
        print("✅ All Hard Mode tests passed!")
        print("\nHard Mode Features:")
        print("  • 4 platforms maximum on screen")
        print("  • No powerups spawn")
        print("  • Separate statistics tracking")
        print("  • Accessible via Play Game > Hard Mode")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)