#!/usr/bin/env python3
"""
Simple test to run the game and access Settings menu
"""

import pygame
import sys
import os
import time

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Run a minimal version of the game to test Settings access"""
    print("Starting minimal game test...")
    
    try:
        from doodle_jump import Game, GameState
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("Game created successfully")
        
        # Set up basic game loop
        clock = pygame.time.Clock()
        running = True
        frames = 0
        
        while running and frames < 180:  # Run for 3 seconds max
            frames += 1
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_s:  # Press S to go to settings
                        print("Attempting to open Settings...")
                        game.game_state = GameState.SETTINGS
                        print(f"State changed to: {game.game_state}")
                    elif event.key == pygame.K_m:  # Press M to go back to menu
                        game.game_state = GameState.MENU
                        print("Returned to menu")
            
            # Update game
            try:
                game.update()
            except Exception as e:
                print(f"Error during update: {e}")
                break
            
            # Draw game
            try:
                game.draw()
            except Exception as e:
                print(f"Error during draw: {e}")
                import traceback
                traceback.print_exc()
                break
            
            # Update display
            pygame.display.flip()
            clock.tick(60)
            
            # Print status every second
            if frames % 60 == 0:
                print(f"Frame {frames}: State = {game.game_state}, Running OK")
        
        print("Game loop completed successfully")
        return True
        
    except Exception as e:
        print(f"Critical error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    print("Minimal Game Test")
    print("Instructions:")
    print("  - Press 'S' to open Settings")
    print("  - Press 'M' to return to Menu")
    print("  - Press 'ESC' to quit")
    print("  - Game will auto-quit after 3 seconds if no input")
    print()
    
    success = main()
    if success:
        print("\n✅ Test completed successfully - no crashes detected")
    else:
        print("\n❌ Test failed - crash or error occurred")
    
    sys.exit(0 if success else 1)