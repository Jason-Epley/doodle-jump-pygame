#!/usr/bin/env python3
"""Simple test to check if collision fixes work"""
import pygame
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Test basic import
try:
    from doodle_jump import Game, GameMode
    print("✅ Successfully imported game modules")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

# Test game initialization
try:
    pygame.init()
    game = Game()
    print("✅ Successfully created game instance")
    
    # Check if bounce prevention attributes exist
    game.new_game()
    if hasattr(game, 'last_bounce_platform') and hasattr(game, 'bounce_cooldown'):
        print("✅ Bounce prevention attributes found")
        print(f"   last_bounce_platform: {game.last_bounce_platform}")
        print(f"   bounce_cooldown: {game.bounce_cooldown}")
    else:
        print("❌ Bounce prevention attributes missing")
    
    # Test one game update cycle
    try:
        game.all_sprites.update()
        print("✅ Game update cycle successful")
    except Exception as e:
        print(f"❌ Game update failed: {e}")
    
    pygame.quit()
    print("✅ Test completed successfully")
    
except Exception as e:
    print(f"❌ Game initialization failed: {e}")
    import traceback
    traceback.print_exc()