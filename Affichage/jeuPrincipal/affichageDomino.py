import os
import pygame
from constantes import FOND_BORDS, OR_LAITON, ARDOISE, OR_SOLAIRE, CYAN_LUNAIRE

OMBRE = (*FOND_BORDS, 150)

TAILLE_MOITIE = 76
TAILLE_SYMBOLE = 16
ECART = 21
ARRONDI = 10
DECALAGE_OMBRE = 4
LISSAGE = 4

ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")

# Position des symboles pour chaque valeur, comme sur un dé
# (colonne, ligne) : -1 = gauche / haut, 0 = milieu, 1 = droite / bas
POSITIONS = {
    0: [],
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
    5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
    6: [(-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)],
}

icones = {}

fonds = {}


# Charge une icône, la réduit à la taille d'un symbole 
def charger_icone(nom, couleur):

    if nom not in icones:
        image = pygame.image.load(os.path.join(ASSETS, nom)).convert_alpha()
        echelle = TAILLE_SYMBOLE / max(image.get_size())
        taille = (round(image.get_width() * echelle), round(image.get_height() * echelle))
        icone = pygame.transform.smoothscale(image, taille)
        icone.fill((0,0,0,255), special_flags=pygame.BLEND_RGBA_MULT)
        icone.fill((*couleur, 0), special_flags=pygame.BLEND_RGBA_ADD)
        icones[nom] = icone

    return icones[nom]


def dessiner_moitie(screen, valeur, centre):

    if valeur % 2 == 0:
        icone = charger_icone("sun-solid-full.svg", OR_SOLAIRE)
    else:
        icone = charger_icone("moon-solid-full.svg", CYAN_LUNAIRE)

    for colonne, ligne in POSITIONS[valeur]:
        position = (centre[0] + colonne * ECART, centre[1] + ligne * ECART)
        screen.blit(icone, icone.get_rect(center=position))


def creer_fond(largeur, hauteur):

    if (largeur, hauteur) not in fonds:
        k = LISSAGE
        taille = (largeur + DECALAGE_OMBRE, hauteur + DECALAGE_OMBRE)
        grand = pygame.Surface((taille[0] * k, taille[1] * k), pygame.SRCALPHA)
        corps = pygame.Rect(0, 0, largeur * k, hauteur * k)

        pygame.draw.rect(grand, OMBRE, corps.move(DECALAGE_OMBRE * k, DECALAGE_OMBRE * k), border_radius=ARRONDI * k)
        pygame.draw.rect(grand, ARDOISE, corps, border_radius=ARRONDI * k)
        pygame.draw.rect(grand, OR_LAITON, corps, 2 * k, border_radius=ARRONDI * k)
        pygame.draw.rect(grand, OR_LAITON, corps.inflate(-8 * k, -8 * k), k, border_radius=(ARRONDI - 4) * k)

        # Trait qui sépare les deux moitiés, avec un petit point doré au milieu
        if hauteur > largeur:
            debut, fin = (10 * k, corps.centery), (corps.right - 10 * k, corps.centery)
        else:
            debut, fin = (corps.centerx, 10 * k), (corps.centerx, corps.bottom - 10 * k)
        pygame.draw.line(grand, OR_LAITON, debut, fin, k)
        pygame.draw.circle(grand, OR_LAITON, corps.center, 3 * k)

        fonds[(largeur, hauteur)] = pygame.transform.smoothscale(grand, taille)

    return fonds[(largeur, hauteur)]


# Affiche un objet Domino centré sur le point (x, y)
# Par défaut un double est affiché debout, les autres dominos sont couchés
def afficher_domino(screen, domino, x, y, vertical=None, inverse=False):

    if vertical is None:
        vertical = domino.estDouble()

    premier, second = domino.value1, domino.value2
    if inverse:
        premier, second = second, premier

    if vertical:
        rect = pygame.Rect(0, 0, TAILLE_MOITIE, 2 * TAILLE_MOITIE)
        decalage = (0, TAILLE_MOITIE // 2)
    else:
        rect = pygame.Rect(0, 0, 2 * TAILLE_MOITIE, TAILLE_MOITIE)
        decalage = (TAILLE_MOITIE // 2, 0)
    rect.center = (x, y)

    screen.blit(creer_fond(rect.width, rect.height), rect.topleft)

    dessiner_moitie(screen, premier, (x - decalage[0], y - decalage[1]))
    dessiner_moitie(screen, second, (x + decalage[0], y + decalage[1]))
