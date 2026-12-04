import pygame
from jeuPrincipal.affichageDomino import afficher_domino, TAILLE_MOITIE, DECALAGE_OMBRE

ESPACE = 4


def placer_dominos(plateau, largeur_max):
    placements = []
    sens = 1
    bord = 0
    axe = 0
    haut_coin = None
    demi_hauteur = 0

    for domino in plateau:
        vertical = domino.estDouble()
        inverse = (sens == -1)
        largeur = TAILLE_MOITIE if vertical else 2 * TAILLE_MOITIE
        hauteur = 2 * TAILLE_MOITIE if vertical else TAILLE_MOITIE

        if haut_coin is not None:
            axe = haut_coin - ESPACE - hauteur // 2
            haut_coin = None

        if sens == 1:
            depasse = bord + largeur > largeur_max
        else:
            depasse = bord - largeur < 0

        if depasse:
            # Virage : le domino est posé debout au-dessus du bout de la ligne,
            vertical, inverse = True, True
            largeur, hauteur = TAILLE_MOITIE, 2 * TAILLE_MOITIE
            bout = bord - sens * ESPACE
            x = bout - largeur if sens == 1 else bout
            y = axe - demi_hauteur - ESPACE - hauteur
            haut_coin = y
            bord = x + largeur if sens == 1 else x
            sens = -sens
        else:
            x = bord if sens == 1 else bord - largeur
            y = axe - hauteur // 2
            bord = bord + sens * (largeur + ESPACE)
            demi_hauteur = hauteur // 2

        placements.append((domino, pygame.Rect(x, y, largeur, hauteur), vertical, inverse))

    return placements


def afficher_plateau(screen, plateau, zone):
    if len(plateau) == 0:
        return

    placements = placer_dominos(plateau, zone.width)
    rects = [rect for domino, rect, vertical, inverse in placements]
    cadre = rects[0].unionall(rects)

    surface = pygame.Surface((cadre.width + DECALAGE_OMBRE, cadre.height + DECALAGE_OMBRE), pygame.SRCALPHA)
    for domino, rect, vertical, inverse in placements:
        centre = (rect.centerx - cadre.left, rect.centery - cadre.top)
        afficher_domino(surface, domino, centre[0], centre[1], vertical, inverse)

    echelle = min(1, zone.width / surface.get_width(), zone.height / surface.get_height())
    if echelle < 1:
        surface = pygame.transform.smoothscale_by(surface, echelle)

    screen.blit(surface, surface.get_rect(center=zone.center))
