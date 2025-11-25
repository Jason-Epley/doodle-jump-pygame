import pygame
import sys
import time

# Add path to import our main game
sys.path.insert(0, '.')

from doodle_jump import Game

def test_reset_confirmation():
    """Test the Reset High Scores confirmation system"""
    
    print("Testing Reset High Scores confirmation system...")
    
    # Initialize pygame
    pygame.init()
    
    # Create game instance
    game = Game()
    
    # Test initial state
    print(f"Initial confirmation state: {game.reset_confirmation_active}")
    print(f"Initial timer: {game.reset_confirmation_timer}")
    
    # Test first press (should activate confirmation)
    print("\n--- Testing First Press ---")
    game.reset_high_scores()
    print(f"After first press - Active: {game.reset_confirmation_active}, Timer: {game.reset_confirmation_timer}")
    
    # Test display during confirmation
    display_value = game.get_option_value_display("Reset High Scores")
    print(f"Display value during confirmation: {display_value}")
    
    # Wait a bit and check timer countdown
    print("\n--- Testing Timer Countdown ---")
    for i in range(3):
        game.reset_confirmation_timer -= 30  # Simulate 30 frames (about 1 second at 30 FPS)
        if game.reset_confirmation_timer <= 0:
            game.reset_confirmation_active = False
            break
        seconds_left = max(1, (game.reset_confirmation_timer + 29) // 30)  # Round up to next second
        display_value = game.get_option_value_display("Reset High Scores")
        print(f"Timer at {game.reset_confirmation_timer} frames, Display: {display_value}")
    
    # Test timeout
    print(f"\n--- After Timeout ---")
    print(f"Confirmation active: {game.reset_confirmation_active}")
    display_value = game.get_option_value_display("Reset High Scores")
    print(f"Display after timeout: {display_value}")
    
    # Test second press within timer window
    print(f"\n--- Testing Second Press Within Timer ---")
    game.reset_high_scores()  # First press
    print(f"After first press: Active={game.reset_confirmation_active}, Timer={game.reset_confirmation_timer}")
    
    # Read current high scores
    try:
        with open('high_scores.json', 'r') as f:
            import json
            before_scores = json.load(f)
            print(f"High scores before reset: {before_scores}")
    except:
        print("Could not read high scores file")
    
    # Second press (should execute reset)
    game.reset_high_scores()  # Second press
    print(f"After second press: Active={game.reset_confirmation_active}")
    
    # Check if high scores were reset
    try:
        with open('high_scores.json', 'r') as f:
            import json
            after_scores = json.load(f)
            print(f"High scores after reset: {after_scores}")
            
            # Verify reset worked
            all_zero = True
            for mode_scores in after_scores.values():
                if any(score != 0 for score in mode_scores):
                    all_zero = False
                    break
            
            if all_zero:
                print("✅ HIGH SCORES SUCCESSFULLY RESET!")
            else:
                print("❌ High scores were not reset properly")
                
    except Exception as e:
        print(f"Error checking high scores after reset: {e}")
    
    pygame.quit()
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_reset_confirmation()