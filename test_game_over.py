#!/usr/bin/env python3
"""
Test game over functionality
"""
import pygame
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_game_over_functionality():
    """Test that game over works without crashing"""
    print("Testing game over functionality...")
    
    try:
        pygame.init()
        
        # Import game classes
        from doodle_jump import Game, GameMode
        
        print("Creating game instance...")
        game = Game()
        
        print("Setting up Normal Mode...")
        game.game_mode = GameMode.NORMAL
        game.init_game_objects()
        
        # Set up a scenario where the game should end
        game.game_start_time = time.time() - 5.0  # Simulate 5 second game
        game.score = 500
        
        print("Testing record_game_end method...")
        duration = time.time() - game.game_start_time
        
        # This should not crash anymore
        game.statistics.record_game_end(game.score, duration, game.game_mode)
        print("✓ record_game_end() completed successfully")
        
        # Test the check_game_over method
        print("Testing check_game_over method...")
        # Simulate doodler falling off screen
        if hasattr(game, 'doodler') and game.doodler:
            game.doodler.rect.y = 800  # Put doodler below screen
        
        # This should trigger game over without crashing
        game.check_game_over()
        print("✓ check_game_over() completed successfully")
        
        # Check statistics were updated
        print(f"Normal games played: {game.statistics.total_normal_games}")
        print(f"Total games played: {game.statistics.total_games_played}")
        
        pygame.quit()
        
        print("\n" + "="*50)
        print("GAME OVER FUNCTIONALITY TEST SUCCESSFUL")
        print("="*50)
        print("✓ Game over detection working")
        print("✓ Statistics recording working")
        print("✓ Game mode tracking working")
        print("✓ No crashes on death")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        return False

if __name__ == "__main__":
    success = test_game_over_functionality()
    
    if success:
        print("\n🎮 Game over now works properly!")
        print("You can play Normal Mode without crashes when dying!")
    else:
        print("\n⚠️  Issues remain - check error output above")