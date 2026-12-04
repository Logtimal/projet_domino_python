import pygame
from jeuPrincipal.affichageMain import afficher_main
from Execution.game import count_points
from bouton import dessiner_bouton
from constantes import LARGEUR, FOND_CENTRE, OR_LAITON, CYAN_LUNAIRE

PANNEAU = pygame.Rect(150, 385, LARGEUR - 300, 362)
HAUTEUR_LIGNE = 48
ECHELLE_DOMINO = 0.27

BOUTON_MANCHE = pygame.Rect(LARGEUR // 2 - 270, PANNEAU.bottom - 60, 260, 45)
BOUTON_MENU = pygame.Rect(LARGEUR // 2 + 10, PANNEAU.bottom - 60, 260, 45)
BOUTON_ENREGISTRER = pygame.Rect(LARGEUR // 2 + 10, PANNEAU.bottom - 60, 260, 45)

COLONNES = [PANNEAU.left + decalage for decalage in (30, 180, 310, 510, 640)]
ENTETES = ["Joueur", "Avait", "Gagné", "Total", "Dominos restants"]


def ecrire(screen, texte, font, position, couleur=OR_LAITON):
    image = font.render(texte, True, couleur)
    screen.blit(image, image.get_rect(midleft=position))


# our chaque joueur, les points qu'il avait, ceux qu'il gagne, son total et les dominos encore en main
def afficher_scores(screen, partie, font, mouse):
    pygame.draw.rect(screen, FOND_CENTRE, PANNEAU, border_radius=14)
    pygame.draw.rect(screen, OR_LAITON, PANNEAU, 2, border_radius=14)

    if partie.gagnant is None:
        titre = "Égalité : personne ne marque de points"
    else:
        titre = (f"Le joueur {partie.gagnant.get_number()} gagne {partie.points_gagnes} points "
                 "(les points restant chez les autres)")
    ecrire(screen, titre, font, (COLONNES[0], PANNEAU.top + 26))

    for x, entete in zip(COLONNES, ENTETES):
        ecrire(screen, entete, font, (x, PANNEAU.top + 66))
    pygame.draw.line(screen, OR_LAITON, (PANNEAU.left + 20, PANNEAU.top + 84), (PANNEAU.right - 20, PANNEAU.top + 84))

    joueurs = sorted(partie.joueurs, key=lambda joueur: joueur.get_number())
    for i, joueur in enumerate(joueurs):
        y = PANNEAU.top + 110 + i * HAUTEUR_LIGNE
        total = partie.scores.get(joueur.get_number(), 0)
        gain = partie.points_gagnes if joueur is partie.gagnant else 0

        couleur = CYAN_LUNAIRE if joueur is partie.gagnant else OR_LAITON

        valeurs = [f"Joueur {joueur.get_number()}", f"{total - gain} pts", f"+ {gain} pts", f"{total} pts"]
        for x, valeur in zip(COLONNES, valeurs):
            ecrire(screen, valeur, font, (x, y), couleur)

        afficher_restants(screen, joueur, font, y)

    texte_manche = (
        "Partie terminée"
        if partie.match_terminee
        else "Manche suivante"
    )
    dessiner_bouton(screen, BOUTON_MANCHE, texte_manche, font, mouse)
    if partie.match_terminee:
        dessiner_bouton(screen, BOUTON_MENU, "Retour au menu", font, mouse)
    else:
        dessiner_bouton(screen, BOUTON_ENREGISTRER, "Enregistrer la partie", font, mouse)


def afficher_restants(screen, joueur, font, y):
    x = COLONNES[4]

    if len(joueur.get_main()) == 0:
        ecrire(screen, "aucun", font, (x, y))
        return

    ecrire(screen, f"{count_points(joueur)} pts", font, (x, y))

    gauche = x + 90
    largeur = min(len(joueur.get_main()) * 31, PANNEAU.right - gauche - 15)
    zone = pygame.Rect(gauche, y - 22, largeur, 44)
    afficher_main(screen, joueur.get_main(), zone, (-1, -1), lambda domino: True, echelle_max=ECHELLE_DOMINO)
