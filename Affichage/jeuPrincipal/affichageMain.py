import pygame
from jeuPrincipal.affichageDomino import afficher_domino, TAILLE_MOITIE, DECALAGE_OMBRE
from constantes import OR_LAITON

ECHELLE_MAX = 0.65
ESPACE = 10
SOULEVEMENT = 10


# Calcul la place de chaque domino de la main
def placer_main(main, zone, echelle_max=ECHELLE_MAX):
    if len(main) == 0:
        return []

    largeur_case = zone.width / len(main)
    echelle = min(echelle_max,(largeur_case - ESPACE) / TAILLE_MOITIE)
    largeur = int(TAILLE_MOITIE * echelle)
    hauteur = 2 * largeur
    total = len(main) * (largeur + ESPACE) - ESPACE
    gauche = zone.centerx - total // 2

    return [
        pygame.Rect(gauche + i * (largeur + ESPACE), zone.centery - hauteur // 2, largeur, hauteur)
        for i in range(len(main))
    ]


def griser(surface):
    grise = pygame.transform.grayscale(surface)
    grise.fill((190,190,190,235), special_flags=pygame.BLEND_RGBA_MULT)
    return grise


def afficher_main(screen, main, zone, mouse, est_jouable, choisi=None, echelle_max=ECHELLE_MAX):
    for domino, rect in zip(main, placer_main(main, zone, echelle_max)):
        surface = pygame.Surface((TAILLE_MOITIE + DECALAGE_OMBRE, 2 * TAILLE_MOITIE + DECALAGE_OMBRE), pygame.SRCALPHA)
        afficher_domino(surface, domino, TAILLE_MOITIE // 2, TAILLE_MOITIE, vertical=True)
        surface = pygame.transform.smoothscale_by(surface, rect.width / TAILLE_MOITIE)

        jouable = est_jouable(domino)
        if not jouable:
            surface = griser(surface)

        if (jouable and rect.collidepoint(mouse)) or domino is choisi:
            rect = rect.move(0, -SOULEVEMENT)
        screen.blit(surface, rect.topleft)

        if domino is choisi:
            pygame.draw.rect(screen, OR_LAITON, rect.inflate(8, 8), 3, border_radius=10)
