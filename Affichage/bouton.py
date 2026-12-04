import pygame
from constantes import ARDOISE, OR_LAITON


# inversé quand la souris est dessus
def couleurs_bouton(rect, mouse):

    if rect.collidepoint(mouse):
        return OR_LAITON, ARDOISE
    return ARDOISE, OR_LAITON

def dessiner_cadre(screen, rect, mouse):

    fond, contenu = couleurs_bouton(rect, mouse)
    pygame.draw.rect(screen, fond, rect, border_radius=10)
    pygame.draw.rect(screen, OR_LAITON, rect, 2, border_radius=10)
    return contenu

def dessiner_bouton(screen, rect, texte, font, mouse):

    contenu = dessiner_cadre(screen, rect, mouse)
    button_text = font.render(texte, True, contenu)
    screen.blit(button_text, button_text.get_rect(center=rect.center))
