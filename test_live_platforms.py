import pygame
from collections import Counter
from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
game = Game()
game.screen = screen
game.game_mode = GameMode.NORMAL
game.start_game()

# Simulate some gameplay updates
for _ in range(100):
    game.update()

# Check platform types after updates
active_types = [p.platform_type.name for p in game.platforms]
active_counts = Counter(active_types)
print('Platforms after 100 updates:')
for ptype, count in sorted(active_counts.items()):
    print(f'  {ptype}: {count}')

# Check if platforms are being added from path
print(f'\nTotal platforms: {len(game.platforms)}')
print(f'Path generated: {game.path_generated}')
print(f'Path platforms marked active: {sum(1 for p in game.path_platforms if p["active"])}')

# Check powerups
print(f'\nPowerups active: {len(game.powerups)}')
if game.powerups:
    powerup_types = [p.powerup_type.name for p in game.powerups]
    print(f'Powerup types: {Counter(powerup_types)}')
