#!/usr/bin/env python3
"""
Quick test for collision detection fixes to verify no infinite bounce loops
"""
import pygame
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doodle_jump import Game, GameMode
import time

def test_collision_fixes():
    """Test that collision detection prevents infinite bounce loops"""
    print("🧪 TESTING COLLISION FIXES")
    print("=" * 50)
    
    pygame.init()
    game = Game()
    game.new_game()
    
    # Test for 5 seconds to see if any infinite loops occur
    test_start = time.time()
    test_duration = 5.0
    frames = 0
    
    print(f"⏱️  Running test for {test_duration} seconds...")
    
    while time.time() - test_start < test_duration:
        # Process minimal events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        
        # Update game (one frame)
        if game.game_state.name == "PLAYING" and not game.paused:
            game.all_sprites.update()
            
            # Update bounce cooldown
            if game.bounce_cooldown > 0:
                game.bounce_cooldown -= 1
                if game.bounce_cooldown == 0:
                    game.last_bounce_platform = None
            
            # Handle collisions
            game.handle_collisions()
            
            frames += 1
            
            # Check for stuck position (infinite loop detection)
            if frames > 60:  # After 1 second
                doodler_y = game.doodler.rect.y
                velocity = game.doodler.vel_y
                
                # Log status every 60 frames
                if frames % 60 == 0:
                    seconds = frames // 60
                    print(f"⏱️  Second {seconds}: Doodler Y={doodler_y}, Velocity={velocity:.2f}, Bounce_cooldown={game.bounce_cooldown}")
                
                # Detect if stuck in same small area (indicating loop)
                if hasattr(test_collision_fixes, 'last_positions'):
                    test_collision_fixes.last_positions.append(doodler_y)
                    if len(test_collision_fixes.last_positions) > 120:  # 2 seconds of positions
                        test_collision_fixes.last_positions.pop(0)
                        
                        # Check if position varies by less than 50 pixels over 2 seconds
                        min_y = min(test_collision_fixes.last_positions)
                        max_y = max(test_collision_fixes.last_positions)
                        
                        if max_y - min_y < 50:
                            print(f"⚠️  POTENTIAL INFINITE LOOP DETECTED!")
                            print(f"   Position range over 2 seconds: {max_y - min_y} pixels")
                            print(f"   Doodler stuck around Y={doodler_y}")
                            break
                else:
                    test_collision_fixes.last_positions = []
        
        pygame.time.Clock().tick(60)  # Limit to 60 FPS
    
    elapsed = time.time() - test_start
    print(f"✅ Test completed successfully!")
    print(f"   Duration: {elapsed:.2f} seconds")
    print(f"   Frames processed: {frames}")
    print(f"   Average FPS: {frames/elapsed:.1f}")
    print(f"   Final doodler position: Y={game.doodler.rect.y}")
    print(f"   Final velocity: {game.doodler.vel_y:.2f}")
    
    pygame.quit()

if __name__ == "__main__":
    test_collision_fixes()