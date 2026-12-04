import pygame
import sys
from jeuPrincipal.ecranPrincipal import ecran_principal
from jeuPrincipal.partie import Partie
from Execution.SaveGame import list_saved_games, load_game
from bouton import dessiner_bouton
from constantes import LARGEUR, HAUTEUR, FOND_BORDS, FOND_CENTRE, OR_LAITON

BOUTONS = [
    "Nouvelle partie",
    "Enregistrer",
    "Importer",
    "Quitter",
]


def choisir_sauvegarde(screen, fond, font):
    bouton_retour = pygame.Rect(0, HAUTEUR - 85, 240, 55)
    bouton_retour.centerx = LARGEUR // 2
    hauteur_ligne = 52
    haut_liste = 205
    lignes_visibles = 7
    premiere_ligne = 0
    message = ""

    try:
        sauvegardes = list_saved_games()
    except OSError as exc:
        sauvegardes = []
        message = f"Impossible de lire le dossier sauvegarde : {exc}"

    while True:
        screen.blit(fond, (0, 0))
        mouse = pygame.mouse.get_pos()

        titre = font.render("Importer une partie", True, OR_LAITON)
        screen.blit(titre, titre.get_rect(center=(LARGEUR // 2, 135)))

        if not sauvegardes and not message:
            texte = font.render("Aucune sauvegarde trouvée.", True, OR_LAITON)
            screen.blit(texte, texte.get_rect(center=(LARGEUR // 2, 290)))

        lignes = sauvegardes[premiere_ligne:premiere_ligne + lignes_visibles]
        for index, chemin in enumerate(lignes):
            bouton = pygame.Rect(
                LARGEUR // 2 - 390,
                haut_liste + index * hauteur_ligne,
                780,
                44,
            )
            dessiner_bouton(screen, bouton, chemin.name, font, mouse)

        if len(sauvegardes) > lignes_visibles:
            indication = font.render(
                "Utilisez la molette pour parcourir les sauvegardes.",
                True,
                OR_LAITON,
            )
            screen.blit(indication, indication.get_rect(center=(LARGEUR // 2, 590)))

        if message:
            erreur = font.render(message[:100], True, OR_LAITON)
            screen.blit(erreur, erreur.get_rect(center=(LARGEUR // 2, 630)))

        dessiner_bouton(screen, bouton_retour, "Retour", font, mouse)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None

            if event.type == pygame.MOUSEWHEEL:
                derniere_premiere_ligne = max(
                    0, len(sauvegardes) - lignes_visibles
                )
                premiere_ligne = max(
                    0,
                    min(
                        derniere_premiere_ligne,
                        premiere_ligne - event.y,
                    ),
                )

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if bouton_retour.collidepoint(event.pos):
                    return None

                for index, chemin in enumerate(lignes):
                    bouton = pygame.Rect(
                        LARGEUR // 2 - 390,
                        haut_liste + index * hauteur_ligne,
                        780,
                        44,
                    )
                    if bouton.collidepoint(event.pos):
                        try:
                            partie = Partie.from_save(load_game(chemin))
                            chemin.unlink()
                        except (OSError, ValueError, TypeError) as exc:
                            message = (
                                f"Impossible de charger {chemin.name} : {exc}"
                            )
                        else:
                            return partie


def creer_fond_menu():

    petit = pygame.Surface((LARGEUR // 4, HAUTEUR // 4))
    centre = petit.get_rect().center
    rayon_max = int((centre[0] ** 2 + centre[1] ** 2) ** 0.5) + 1

    for rayon in range(rayon_max, 0, -1):
        couleur = pygame.Color(*FOND_CENTRE).lerp(FOND_BORDS, rayon / rayon_max)
        pygame.draw.circle(petit, couleur, centre, rayon)

    return pygame.transform.smoothscale(petit, (LARGEUR, HAUTEUR))


def choisir_nb_joueurs(screen, fond, font):

    retour = pygame.Rect(0, 520, 300, 60)
    retour.centerx = LARGEUR // 2

    while True:

        screen.blit(fond, (0, 0))
        mouse = pygame.mouse.get_pos()

        question = font.render("Combien de joueurs vont jouer ?", True, OR_LAITON)
        screen.blit(question, question.get_rect(center=(LARGEUR // 2, 260)))

        boutons = {}
        for nombre in range(1, 5):
            button = pygame.Rect(LARGEUR // 2 - 230 + (nombre - 1) * 120, 340, 100, 100)
            dessiner_bouton(screen, button, str(nombre), font, mouse)
            boutons[nombre] = button

        dessiner_bouton(screen, retour, "Retour", font, mouse)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                for nombre, button in boutons.items():
                    if button.collidepoint(event.pos):
                        return nombre

                if retour.collidepoint(event.pos):
                    return None

        pygame.display.update()


def start_menu():

    pygame.init()

    screen = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption("Domino")

    font = pygame.font.SysFont("Corbel", 32)
    title_font = pygame.font.SysFont("Corbel", 130, bold=True)
    fond = creer_fond_menu()

    while True:

        screen.blit(fond, (0, 0))
        mouse = pygame.mouse.get_pos()

        title_text = title_font.render("Domino", True, OR_LAITON)
        screen.blit(title_text, title_text.get_rect(center=(LARGEUR // 2, 140)))

        boutons = {}
        for i, texte in enumerate(BOUTONS):
            button = pygame.Rect(0, 270 + i * 85, 600, 60)
            button.centerx = LARGEUR // 2
            dessiner_bouton(screen, button, texte, font, mouse)

            boutons[texte] = button

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if boutons["Nouvelle partie"].collidepoint(event.pos):
                    nb_joueurs = choisir_nb_joueurs(screen, fond, font)
                    if nb_joueurs is not None:
                        ecran_principal(nb_joueurs)

                elif boutons["Importer"].collidepoint(event.pos):
                    partie = choisir_sauvegarde(screen, fond, font)
                    if partie is not None:
                        ecran_principal(len(partie.joueurs), partie=partie)

                # "Enregistrer" ne fait rien depuis le menu principal.
                elif boutons["Quitter"].collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
