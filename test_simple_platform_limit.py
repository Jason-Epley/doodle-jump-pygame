#!/usr/bin/env python3
"""
Quick working implementation of 10 platform limit
"""

import pygame
import sys
import os

# Add the main directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_platform_limit():
    """Test a simpler implementation of platform limiting"""
    print("🎯 Creating a simple 10 platform limit demonstration...")
    
    try:
        from doodle_jump import Game, GameState, PlatformType
        
        # Initialize pygame
        pygame.init()
        
        # Create game
        game = Game()
        print("✅ Game initialized")
        
        # Start the game
        game.start_game()
        print(f"📊 Initial platform count: {len(game.platforms)}")
        
        # Add a simple enforcement method to the game object
        def simple_enforce_platform_limit(self):
            """Simple platform limit enforcement"""
            while len(self.platforms) > self.max_platforms:
                # Find the lowest (oldest) platform
                platforms_list = list(self.platforms)
                platforms_list.sort(key=lambda p: p.rect.y, reverse=True)
                
                # Remove the lowest platform (farthest below camera)
                if platforms_list:
                    platform_to_remove = platforms_list[0]
                    self.platforms.remove(platform_to_remove)
                    self.all_sprites.remove(platform_to_remove)
                    self.platform_pool.return_platform(platform_to_remove)
                    print(f"   🗑️  Removed platform at Y={platform_to_remove.rect.y}, count now: {len(self.platforms)}")
                else:
                    break
        
        # Bind the method to the game instance
        import types
        game.simple_enforce_platform_limit = types.MethodType(simple_enforce_platform_limit, game)
        
        print(f"\n🎮 Testing simple platform management:")
        
        # Force add some platforms to test
        for i in range(15):
            x = 100 + (i * 50) % 600
            y = game.camera_y - (i * 100)
            platform = game.platform_pool.get_platform(x, y, PlatformType.STATIC, game)
            game.platforms.add(platform)
            game.all_sprites.add(platform)
        
        print(f"   After adding 15 platforms: {len(game.platforms)} total")
        
        # Apply our simple enforcement
        game.simple_enforce_platform_limit()
        print(f"   After simple enforcement: {len(game.platforms)} total")
        
        # Verify it's at or below the limit
        if len(game.platforms) <= game.max_platforms:
            print(f"   ✅ Platform count is within limit!")
            return True
        else:
            print(f"   ❌ Platform count still exceeds limit")
            return False
        
    except Exception as e:
        print(f"❌ Error during simple platform limit test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        pygame.quit()

if __name__ == "__main__":
    success = test_simple_platform_limit()
    
    if success:
        print("\n🎉 SIMPLE PLATFORM LIMIT: SUCCESS!")
        print("")
        print("💡 RECOMMENDED IMPLEMENTATION:")
        print("   Add this method to your Game class in doodle_jump.py:")
        print("")
        print("   def enforce_simple_platform_limit(self):")
        print("       '''Simple platform limit enforcement'''")
        print("       while len(self.platforms) > self.max_platforms:")
        print("           # Remove oldest (lowest) platforms")
        print("           platforms_list = list(self.platforms)")
        print("           platforms_list.sort(key=lambda p: p.rect.y, reverse=True)")
        print("           if platforms_list:")
        print("               old_platform = platforms_list[0]")
        print("               self.platforms.remove(old_platform)")
        print("               self.all_sprites.remove(old_platform)")
        print("               self.platform_pool.return_platform(old_platform)")
        print("")
        print("   Then call this method after platform generation:")
        print("   • In generate_platforms_above() at the end")
        print("   • In the main game loop after optimize_platforms()")
        print("   • After any emergency platform generation")
        print("")
        print("✨ This ensures exactly 10 platforms maximum!")
    else:
        print("\n❌ Simple platform limit test failed")
    
    sys.exit(0 if success else 1)