"""Test Hard mode platform positions"""
import pygame
pygame.init()

from doodle_jump import Game, GameMode

g = Game()
g.game_mode = GameMode.HARD
g.start_game()

plats = sorted([p for p in g.platforms if not getattr(p, 'is_starting_platform', False)], key=lambda p: p.rect.y)

print('=' * 80)
print('HARD MODE PLATFORM POSITIONS')
print('=' * 80)
print(f'Doodler center X: {g.doodler.rect.centerx}')
print(f'Doodler Y: {g.doodler.rect.y}\n')

starting_plat = [p for p in g.platforms if getattr(p, 'is_starting_platform', False)]
if starting_plat:
    sp = starting_plat[0]
    print(f'Starting platform: X={sp.rect.x}, CenterX={sp.rect.centerx}, Y={sp.rect.y}\n')

print('First 8 platforms above starting platform:')
for i, p in enumerate(plats[:8]):
    h_dist = abs(p.rect.centerx - g.doodler.rect.centerx)
    if i > 0:
        h_dist_prev = abs(p.rect.centerx - plats[i-1].rect.centerx)
        print(f'Platform {i}: X={p.rect.x:3d}, CenterX={p.rect.centerx:3d}, Y={p.rect.y:4d} | '
              f'H-dist from doodler: {h_dist:3d}px, from prev: {h_dist_prev:3d}px')
    else:
        print(f'Platform {i}: X={p.rect.x:3d}, CenterX={p.rect.centerx:3d}, Y={p.rect.y:4d} | '
              f'H-dist from doodler: {h_dist:3d}px')

print('\n' + '=' * 80)
print('REACHABILITY CHECK (Hard mode limit: 70px)')
print('=' * 80)
for i in range(1, min(8, len(plats))):
    h_dist = abs(plats[i].rect.centerx - plats[i-1].rect.centerx)
    status = 'OK' if h_dist <= 70 else 'UNREACHABLE!'
    print(f'Platform {i-1} -> {i}: {h_dist}px [{status}]')

pygame.quit()
