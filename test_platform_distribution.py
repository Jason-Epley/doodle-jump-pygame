import pygame
from collections import Counter
from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
game = Game()
game.screen = screen
game.game_mode = GameMode.NORMAL
game.start_game()

# Check first 100 platforms
types = [p['type'].name for p in game.path_platforms[:100]]
counts = Counter(types)
print("Platform type distribution (first 100 platforms):")
for ptype, count in sorted(counts.items()):
    percentage = (count / 100) * 100
    print(f"  {ptype:15s}: {count:3d} ({percentage:5.1f}%)")

# Check for rare types
print("\nSearching for CONVEYOR, PORTAL, DISAPPEARING in first 100:")
for i, p in enumerate(game.path_platforms[:100]):
    if p['type'].name in ['CONVEYOR', 'PORTAL', 'DISAPPEARING']:
        print(f"  Platform {i}: {p['type'].name} at y={p['y']:.0f}")

pygame.quit()
