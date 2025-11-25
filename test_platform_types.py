import pygame
from collections import Counter
from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
game = Game()
game.screen = screen
game.game_mode = GameMode.NORMAL
game.start_game()

# Check path composition
path_types = [p['type'].name for p in game.path_platforms[:100]]  # First 100 platforms
type_counts = Counter(path_types)
print('First 100 platforms in path:')
for ptype, count in sorted(type_counts.items()):
    print(f'  {ptype}: {count}')

# Check currently active platforms
active_types = [p.platform_type.name for p in game.platforms]
active_counts = Counter(active_types)
print('\nCurrently active platforms:')
for ptype, count in sorted(active_counts.items()):
    print(f'  {ptype}: {count}')

print(f'\nTotal path platforms: {len(game.path_platforms)}')
print(f'Total active platforms: {len(game.platforms)}')
