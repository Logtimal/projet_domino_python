import os
import pygame
import sys

# Ajoute la racine du projet aux chemins d'import, pour pouvoir utiliser le dossier Objets
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from menu.menu import start_menu

WHITE = (255,255,255)

def game():
    screen = pygame.display.get_surface()
    font = pygame.font.SysFont("Corbel", 40)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.fill((40, 40, 40))

        text = font.render("Game Started!", True, WHITE)
        screen.blit(text, (250, 350))

        pygame.display.update()

start_menu()
