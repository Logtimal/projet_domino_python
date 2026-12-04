import os
from Execution.SaveGame import save_game
import pygame
import sys
from jeuPrincipal.affichagePlateau import afficher_plateau
from jeuPrincipal.affichageMain import afficher_main, placer_main
from jeuPrincipal.affichageScores import (
    afficher_scores,
    BOUTON_MANCHE,
    BOUTON_MENU,
    BOUTON_ENREGISTRER as BOUTON_ENREGISTRER_SCORE,
)
from jeuPrincipal.partie import Partie
from bouton import dessiner_cadre, dessiner_bouton
from constantes import LARGEUR, HAUTEUR, FOND_CENTRE, OR_LAITON

IMAGE_FOND = os.path.join(os.path.dirname(__file__), "..", "assets", "image_fond.jpg")

BOUTON_FLECHE = pygame.Rect(20, 20, 70, 50)
BULLE = pygame.Rect(110, 15, 500, 70)
BOUTON_ENREGISTRER = pygame.Rect(125, 27, 170, 46)
BOUTON_QUITTER = pygame.Rect(310, 27, 285, 46)

ZONE_PLATEAU = pygame.Rect(110, 100, LARGEUR - 220, 455)
ZONE_MAIN = pygame.Rect(170, 615, 970, 110)
ZONE_PLATEAU_FIN = pygame.Rect(110, 100, LARGEUR - 220, 270)

BOUTON_DEBUT = pygame.Rect(LARGEUR // 2 - 230, 560, 220, 40)
BOUTON_FIN = pygame.Rect(LARGEUR // 2 + 10, 560, 220, 40)
BOUTON_PIOCHER = pygame.Rect(1155, 640, 150, 55)

CENTRE_TEXTE = 880
DELAI_IA = 1000


def dessiner_fleche(screen, bulle_ouverte, mouse):

    couleur_fleche = dessiner_cadre(screen, BOUTON_FLECHE, mouse)

    gauche = (BOUTON_FLECHE.left + 15, BOUTON_FLECHE.centery)
    droite = (BOUTON_FLECHE.right - 15, BOUTON_FLECHE.centery)

    if bulle_ouverte:
        pointe, direction = gauche, 1
    else:
        pointe, direction = droite, -1

    x = pointe[0] + direction * 12
    pygame.draw.line(screen, couleur_fleche, gauche, droite, 4)
    pygame.draw.lines(screen, couleur_fleche, False, [(x, pointe[1] - 11), pointe, (x, pointe[1] + 11)], 4)


def dessiner_bulle(screen, font, mouse):

    pygame.draw.rect(screen, FOND_CENTRE, BULLE, border_radius=12)
    pygame.draw.rect(screen, OR_LAITON, BULLE, 2, border_radius=12)

    for button, texte in ((BOUTON_ENREGISTRER, "Enregistrer"), (BOUTON_QUITTER, "Quitter sans enregistrer")):
        dessiner_bouton(screen, button, texte, font, mouse)


def dessiner_texte(screen, texte, font, centre):

    if texte == "":
        return

    image = font.render(texte, True, OR_LAITON)
    rect = image.get_rect(center=centre)
    pygame.draw.rect(screen, FOND_CENTRE, rect.inflate(24, 6), border_radius=10)
    screen.blit(image, rect)


def dessiner_partie(screen, partie, font, mouse):

    joueur = partie.joueur_courant()

    if not partie.terminee:
        suffixe = " (IA)" if partie.est_ia(joueur) else ""
        dessiner_texte(screen, f"Au tour de {joueur.get_name()}{suffixe}", font, (CENTRE_TEXTE, 35))
    dessiner_texte(screen, partie.message, font, (CENTRE_TEXTE, 70))

    if partie.terminee:
        afficher_plateau(screen, partie.plateau, ZONE_PLATEAU_FIN)
        afficher_scores(screen, partie, font, mouse)
        return

    if len(partie.plateau) > 0:
        afficher_plateau(screen, partie.plateau, ZONE_PLATEAU)
    elif not partie.est_ia(joueur):
        dessiner_texte(screen, "Clique sur un domino pour commencer", font, ZONE_PLATEAU.center)

    # La main de l'IA reste cachée
    if partie.est_ia(joueur):
        texte = f"L'IA réfléchit... ({len(joueur.get_main())} dominos en main)"
        dessiner_texte(screen, texte, font, ZONE_MAIN.center)
        return

    afficher_main(screen, joueur.get_main(), ZONE_MAIN, mouse, partie.est_jouable, partie.en_attente)

    if partie.en_attente is not None:
        dessiner_bouton(screen, BOUTON_DEBUT, "Poser au début", font, mouse)
        dessiner_bouton(screen, BOUTON_FIN, "Poser à la fin", font, mouse)

    if partie.peut_piocher():
        dessiner_bouton(screen, BOUTON_PIOCHER, f"Piocher ({len(partie.pioche)})", font, mouse)


def cliquer_partie(partie, position):

    if partie.est_ia(partie.joueur_courant()):
        return

    if partie.en_attente is not None:
        if BOUTON_DEBUT.collidepoint(position):
            partie.choisir_cote(True)
            return
        if BOUTON_FIN.collidepoint(position):
            partie.choisir_cote(False)
            return

    if BOUTON_PIOCHER.collidepoint(position):
        partie.piocher()
        return

    main = partie.joueur_courant().get_main()
    for domino, rect in zip(main, placer_main(main, ZONE_MAIN)):
        if rect.collidepoint(position):
            partie.choisir(domino)
            return


def ecran_principal(types=None, noms=None, partie=None):

    screen = pygame.display.set_mode((LARGEUR, HAUTEUR))

    fond = pygame.image.load(IMAGE_FOND).convert()
    fond = pygame.transform.smoothscale(fond, (LARGEUR, HAUTEUR))

    font = pygame.font.SysFont("Corbel", 28)
    bulle_ouverte = False
    if partie is None:
        partie = Partie(types, noms)
    derniere_action = pygame.time.get_ticks()

    while True:

        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if BOUTON_FLECHE.collidepoint(event.pos):
                    bulle_ouverte = not bulle_ouverte

                elif bulle_ouverte and BOUTON_ENREGISTRER.collidepoint(event.pos):
                    try:
                        save_game(partie)
                    except OSError as exc:
                        partie.message = f"Échec de la sauvegarde : {exc}"
                    else:
                        return

                elif bulle_ouverte and BOUTON_QUITTER.collidepoint(event.pos):
                    return

                elif partie.terminee and BOUTON_MANCHE.collidepoint(event.pos):
                    if not partie.match_terminee:
                        partie = Partie(joueurs=partie.joueurs)
                        bulle_ouverte = False
                        derniere_action = pygame.time.get_ticks()

                elif (
                    partie.terminee
                    and not partie.match_terminee
                    and BOUTON_ENREGISTRER_SCORE.collidepoint(event.pos)
                ):
                    try:
                        save_game(partie)
                    except OSError as exc:
                        partie.message = f"Échec de la sauvegarde : {exc}"
                    else:
                        return

                elif (
                    partie.terminee
                    and partie.match_terminee
                    and BOUTON_MENU.collidepoint(event.pos)
                ):
                    return

                elif not (bulle_ouverte and BULLE.collidepoint(event.pos)):
                    cliquer_partie(partie, event.pos)
                    derniere_action = pygame.time.get_ticks()

        if (not partie.terminee and not bulle_ouverte and partie.est_ia(partie.joueur_courant())
                and pygame.time.get_ticks() - derniere_action >= DELAI_IA):
            partie.jouer_ia()
            derniere_action = pygame.time.get_ticks()

        screen.blit(fond, (0, 0))
        dessiner_partie(screen, partie, font, mouse)
        dessiner_fleche(screen, bulle_ouverte, mouse)

        if bulle_ouverte:
            dessiner_bulle(screen, font, mouse)

        pygame.display.update()
