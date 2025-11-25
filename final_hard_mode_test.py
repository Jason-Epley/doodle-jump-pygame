#!/usr/bin/env python3

import pygame
from doodle_jump import Game, GameMode

pygame.init()
game = Game()
game.game_mode = GameMode.HARD
game.start_game()

print('Hard Mode Final Test:')
print(f'Doodler position: {game.doodler.rect.center}')

all_within_range = True
for i, platform in enumerate(game.platforms):
    dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
    within_range = dist <= 80  # Conservative reach check
    status = '✅' if within_range else '❌'
    print(f'Platform {i+1}: {platform.rect.center}, distance: {dist}px {status}')
    if not within_range:
        all_within_range = False

print(f'\nResult: {"All platforms reachable!" if all_within_range else "Some platforms may be unreachable"}')

# Test additional generation
print('\n=== Testing additional generation ===')
initial_count = len(game.platforms)
game.generate_platforms_above()

new_platforms = list(game.platforms)[initial_count:]
for i, platform in enumerate(new_platforms):
    dist = abs(platform.rect.centerx - game.doodler.rect.centerx)
    within_range = dist <= 80
    status = '✅' if within_range else '❌'
    print(f'New Platform {i+1}: {platform.rect.center}, distance: {dist}px {status}')
    if not within_range:
        all_within_range = False

print(f'\nFinal Result: {"All platforms reachable!" if all_within_range else "Some platforms may be unreachable"}')
pygame.quit()