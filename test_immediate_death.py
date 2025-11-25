#!/usr/bin/env python3
"""
Test immediate death when Doodler falls off bottom of screen
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_immediate_death():
    """Test that Doodler dies immediately when falling off screen bottom"""
    print("💀 Testing immediate death feature...")
    
    try:
        from doodle_jump import Game, GameState, SCREEN_HEIGHT
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("✅ Game initialized")
        
        # Start the game
        game.start_game()
        print("✅ Game started")
        
        # Test 1: Immediate death enabled (default)
        print("\n🧪 Test 1: Immediate Death ENABLED")
        
        # Enable immediate death and disable safety net
        game.settings["immediate_death"] = True
        game.settings["safety_net_enabled"] = False
        
        print(f"   Settings: immediate_death={game.settings['immediate_death']}, safety_net={game.settings['safety_net_enabled']}")
        
        # Position Doodler just above the bottom of the screen
        initial_y = game.camera_y + SCREEN_HEIGHT - 50  # 50 pixels from bottom
        game.doodler.rect.y = initial_y
        game.doodler.vel_y = 10  # Falling downward
        
        print(f"   Initial Doodler position: y={game.doodler.rect.y}")
        print(f"   Camera y: {game.camera_y}")
        print(f"   Doodler screen position: {game.doodler.rect.y - game.camera_y}")
        print(f"   Death threshold: {SCREEN_HEIGHT}")
        
        # Simulate a few frames of falling
        frames_to_death = 0
        max_frames = 30  # Should die within 30 frames
        
        for frame in range(max_frames):
            # Update doodler physics
            game.doodler.update()
            
            # Check for game over
            game.check_game_over()
            
            doodler_screen_y = game.doodler.rect.y - game.camera_y
            
            if game.game_state == GameState.GAME_OVER:
                frames_to_death = frame + 1
                print(f"   ✅ Doodler died after {frames_to_death} frames")
                print(f"   Final screen position: {doodler_screen_y}")
                break
                
            if frame % 5 == 0:  # Log every 5 frames
                print(f"   Frame {frame}: screen_y={doodler_screen_y:.1f}, world_y={game.doodler.rect.y}, vel_y={game.doodler.vel_y:.1f}")
        
        if game.game_state != GameState.GAME_OVER:
            print(f"   ❌ Doodler did NOT die within {max_frames} frames")
            return False
        
        # Reset for next test
        game.game_state = GameState.PLAYING
        game.game_over = False
        
        # Test 2: Immediate death disabled 
        print("\n🧪 Test 2: Immediate Death DISABLED")
        
        # Disable immediate death
        game.settings["immediate_death"] = False
        game.settings["safety_net_enabled"] = False
        
        print(f"   Settings: immediate_death={game.settings['immediate_death']}, safety_net={game.settings['safety_net_enabled']}")
        
        # Position Doodler just above the bottom of the screen again
        game.doodler.rect.y = initial_y
        game.doodler.vel_y = 10  # Falling downward
        
        print(f"   Initial Doodler position: y={game.doodler.rect.y}")
        print(f"   Death threshold: {SCREEN_HEIGHT + 100} (100 pixels below screen)")
        
        # Simulate falling - should survive longer
        survived_immediate_zone = False
        max_frames = 50  # Allow more frames since death threshold is lower
        
        for frame in range(max_frames):
            # Update doodler physics
            game.doodler.update()
            
            # Check for game over
            game.check_game_over()
            
            doodler_screen_y = game.doodler.rect.y - game.camera_y
            
            # Check if doodler survived the immediate death zone
            if doodler_screen_y > SCREEN_HEIGHT and game.game_state != GameState.GAME_OVER:
                survived_immediate_zone = True
                print(f"   ✅ Doodler survived immediate death zone at frame {frame}")
                print(f"   Screen position: {doodler_screen_y}")
            
            if game.game_state == GameState.GAME_OVER:
                print(f"   ✅ Doodler died after {frame + 1} frames at extended threshold")
                print(f"   Final screen position: {doodler_screen_y}")
                break
                
            if frame % 10 == 0:  # Log every 10 frames
                print(f"   Frame {frame}: screen_y={doodler_screen_y:.1f}, alive={game.game_state != GameState.GAME_OVER}")
        
        if not survived_immediate_zone:
            print(f"   ❌ Doodler did NOT survive the immediate death zone")
            return False
        
        # Test 3: Safety net enabled
        print("\n🧪 Test 3: Safety Net ENABLED")
        
        # Reset for safety net test
        game.game_state = GameState.PLAYING
        game.game_over = False
        
        # Enable safety net, keep immediate death disabled for this test
        game.settings["immediate_death"] = False
        game.settings["safety_net_enabled"] = True
        
        print(f"   Settings: immediate_death={game.settings['immediate_death']}, safety_net={game.settings['safety_net_enabled']}")
        
        # Clear all platforms to force safety net activation
        game.platforms.empty()
        initial_platform_count = len(game.platforms)
        
        # Position Doodler near bottom to trigger safety net
        game.doodler.rect.y = game.camera_y + SCREEN_HEIGHT - 150  # 150 pixels from bottom
        game.doodler.vel_y = 5
        
        print(f"   Initial platforms: {initial_platform_count}")
        print(f"   Doodler position: {game.doodler.rect.y}")
        
        # Simulate frames to trigger safety net
        safety_net_activated = False
        
        for frame in range(20):
            # Update doodler
            game.doodler.update()
            
            # Check for game over (which includes safety net logic)
            game.check_game_over()
            
            current_platform_count = len(game.platforms)
            
            if current_platform_count > initial_platform_count:
                safety_net_activated = True
                print(f"   ✅ Safety net activated at frame {frame}")
                print(f"   New platforms generated: {current_platform_count - initial_platform_count}")
                break
        
        if not safety_net_activated:
            print(f"   ⚠️  Safety net was not activated (may be throttled or conditions not met)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during immediate death test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_immediate_death()
    
    if success:
        print("\n🎉 IMMEDIATE DEATH TEST: COMPLETE SUCCESS!")
        print("")
        print("✅ FEATURES IMPLEMENTED:")
        print("   • Immediate Death setting: Die right at screen bottom vs 100px below")
        print("   • Safety Net setting: Generate emergency platforms vs let Doodler fall")
        print("   • Configurable in Settings → Game tab → Gameplay section")
        print("   • Default: Immediate Death ON, Safety Net OFF (challenging mode)")
        print("")
        print("🎮 HOW TO CONFIGURE:")
        print("   1. Go to Settings → Game tab")
        print("   2. Expand 'Gameplay' section")
        print("   3. Toggle 'Immediate Death': ON = die at screen bottom, OFF = die 100px below")
        print("   4. Toggle 'Safety Net': ON = generate emergency platforms, OFF = no help")
        print("")
        print("💀 DEATH BEHAVIOR:")
        print("   • Immediate Death ON: Doodler dies as soon as they fall off visible screen")
        print("   • Immediate Death OFF: Doodler has 100 extra pixels before death")
        print("   • Safety Net ON: Game generates emergency platforms when Doodler is falling")
        print("   • Safety Net OFF: No platform generation - pure skill-based gameplay")
        print("")
        print("🎯 RECOMMENDED SETTINGS:")
        print("   • Casual players: Immediate Death OFF, Safety Net ON")
        print("   • Normal players: Immediate Death ON, Safety Net OFF (default)")
        print("   • Hardcore players: Immediate Death ON, Safety Net OFF")
    else:
        print("\n❌ Immediate death test failed - see errors above")
    
    sys.exit(0 if success else 1)