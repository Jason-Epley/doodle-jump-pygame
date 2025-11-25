import pygame
from doodle_jump import Game, GameMode, SCREEN_WIDTH, SCREEN_HEIGHT

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
game = Game()
game.screen = screen
game.game_mode = GameMode.NORMAL
game.start_game()

print("First 30 platforms in path:")
for i, p in enumerate(game.path_platforms[:30]):
    powerup = f" + {p['powerup']['type'].name}" if 'powerup' in p else ""
    print(f"{i}: y={p['y']:6.0f}, type={p['type'].name:15s}{powerup}")

print(f"\nTotal platforms in path: {len(game.path_platforms)}")
pygame.quit()
