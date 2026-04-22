# =============================================================
#  main.py  —  Point d'entrée du jeu King Kong
# =============================================================
#
#  UTILISATION :
#    python main.py
#
#  Ce fichier fait exactement 3 choses :
#    1. Initialise Pygame
#    2. Crée la fenêtre et l'horloge
#    3. Lance la boucle de jeu via Game.run()
#
# =============================================================

import pygame
from src.constants import SCREEN_W, SCREEN_H, TITLE, FPS
from src.game      import Game


def main():
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    clock  = pygame.time.Clock()
    Game(screen, clock).run()
    pygame.quit()


if __name__ == "__main__":
    main()
