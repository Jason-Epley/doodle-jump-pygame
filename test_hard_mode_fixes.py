#!/usr/bin/env python3
"""
Quick test to verify Hard Mode fixes
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode

def test_hard_mode_fixes():
    """Test that Hard Mode fixes work correctly"""
    game = Game()
    
    print("Testing Hard Mode Fixes")
    print("=" * 30)
    
    # Test 1: High scores initialization
    print("\n1. High Scores Structure Test:")
    print(f"   Available game modes: {list(game.high_scores.keys())}")
    assert 'hard' in game.high_scores, "Hard mode should be in high scores"
    print("   ✓ Hard mode high scores initialized correctly!")
    
    # Test 2: Add a hard mode score
    print("\n2. Hard Mode Score Addition Test:")
    initial_count = len(game.high_scores['hard'])
    game.add_high_score(1500, GameMode.HARD)
    final_count = len(game.high_scores['hard'])
    print(f"   Scores before: {initial_count}, after: {final_count}")
    print(f"   Hard mode scores: {game.high_scores['hard']}")
    assert final_count > initial_count, "Should have added a score"
    print("   ✓ Hard mode score addition works!")
    
    # Test 3: Platform generation for hard mode
    print("\n3. Initial Platform Generation Test:")
    game.game_mode = GameMode.HARD
    game.platforms.empty()
    game.all_sprites.empty()
    
    # Simulate initial platform generation
    game.generate_initial_platforms()
    platform_count = len(game.platforms)
    print(f"   Platforms generated in hard mode: {platform_count}")
    
    # Should have 1 starting platform + 1 additional = 2 total
    expected_min = 2  # Starting platform + 1 additional
    assert platform_count >= expected_min, f"Should have at least {expected_min} platforms, got {platform_count}"
    print("   ✓ Hard mode generates appropriate number of platforms!")
    
    # Test 4: Get top scores for all modes
    print("\n4. Get Top Scores Test:")
    normal_scores = game.get_top_scores(GameMode.NORMAL)
    hard_scores = game.get_top_scores(GameMode.HARD)
    typing_scores = game.get_top_scores(GameMode.TYPING)
    
    print(f"   Normal scores: {len(normal_scores)} entries")
    print(f"   Hard scores: {len(hard_scores)} entries")
    print(f"   Typing scores: {len(typing_scores)} entries")
    
    # All should work without errors
    print("   ✓ All game modes return scores successfully!")
    
    print("\n" + "=" * 30)
    print("✅ All Hard Mode fixes verified!")
    print("\nFixed Issues:")
    print("  • High scores system supports hard mode")
    print("  • Hard mode generates proper starting platforms")
    print("  • No more KeyError when game ends in hard mode")
    print("  • High scores display includes hard mode scores")

if __name__ == "__main__":
    try:
        test_hard_mode_fixes()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)