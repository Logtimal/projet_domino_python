import pygame
import sys
import Execution.ia as ia
from jeuPrincipal.ecranPrincipal import ecran_principal
from bouton import dessiner_bouton
from constantes import LARGEUR, HAUTEUR, FOND_BORDS, FOND_CENTRE, OR_LAITON

GRIS = (110, 110, 120)
LONGUEUR_NOM = 10  # pour que le nom tienne dans le tableau des scores

BOUTONS = [
    "Nouvelle partie",
    "Enregistrer",
    "Importer",
    "Quitter",
]


def creer_fond_menu():

    petit = pygame.Surface((LARGEUR // 4, HAUTEUR // 4))
    centre = petit.get_rect().center
    rayon_max = int((centre[0] ** 2 + centre[1] ** 2) ** 0.5) + 1

    for rayon in range(rayon_max, 0, -1):
        couleur = pygame.Color(*FOND_CENTRE).lerp(FOND_BORDS, rayon / rayon_max)
        pygame.draw.circle(petit, couleur, centre, rayon)

    return pygame.transform.smoothscale(petit, (LARGEUR, HAUTEUR))


def choisir_joueurs(screen, fond, font):

    nb_joueurs = 2
    types = [ia.HUMAIN] * 4
    noms = [""] * 4
    champ_actif = None  # numéro de la case de nom en cours de saisie
    choix = [(ia.HUMAIN, "Humain"), (ia.IA_FACILE, "IA facile"), (ia.IA_DIFFICILE, "IA difficile (bientôt)")]

    commencer = pygame.Rect(0, 565, 300, 60)
    commencer.centerx = LARGEUR // 2
    retour = pygame.Rect(0, 645, 300, 60)
    retour.centerx = LARGEUR // 2

    while True:

        screen.blit(fond, (0, 0))
        mouse = pygame.mouse.get_pos()

        question = font.render("Combien de joueurs vont jouer ?", True, OR_LAITON)
        screen.blit(question, question.get_rect(center=(LARGEUR // 2, 60)))

        boutons_nombre = {}
        for nombre in range(1, 5):
            button = pygame.Rect(LARGEUR // 2 - 220 + (nombre - 1) * 120, 100, 80, 80)

            dessiner_bouton(screen, button, str(nombre), font, button.center if nombre == nb_joueurs else mouse)
            boutons_nombre[nombre] = button

        aide = font.render("Cliquez sur une case pour saisir un nom", True, GRIS)
        screen.blit(aide, aide.get_rect(center=(LARGEUR // 2, 210)))

        champs = []
        boutons_type = []
        for i in range(nb_joueurs):
            y = 242 + i * 80
            champ = pygame.Rect(LARGEUR // 2 - 480, y, 230, 60)
            pygame.draw.rect(screen, FOND_BORDS, champ, border_radius=10)
            pygame.draw.rect(screen, OR_LAITON if champ_actif == i else GRIS, champ, 2, border_radius=10)
            if champ_actif == i:
                nom = font.render(noms[i] + "|", True, OR_LAITON)
            else:
                nom = font.render(noms[i] or f"Joueur {i + 1}", True, OR_LAITON if noms[i] else GRIS)
            screen.blit(nom, nom.get_rect(midleft=(champ.left + 15, champ.centery)))
            champs.append(champ)

            for j, (valeur, texte) in enumerate(choix):
                button = pygame.Rect(LARGEUR // 2 - 230 + j * 215, y, 200 if j < 2 else 320, 60)

                if valeur == ia.IA_DIFFICILE:
                    pygame.draw.rect(screen, GRIS, button, 2, border_radius=10)
                    image = font.render(texte, True, GRIS)
                    screen.blit(image, image.get_rect(center=button.center))
                    continue

                dessiner_bouton(screen, button, texte, font, button.center if types[i] == valeur else mouse)
                boutons_type.append((button, i, valeur))

        dessiner_bouton(screen, commencer, "Commencer", font, mouse)
        dessiner_bouton(screen, retour, "Retour", font, mouse)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if champ_actif is not None and event.type == pygame.TEXTINPUT:
                noms[champ_actif] = (noms[champ_actif] + event.text)[:LONGUEUR_NOM]

            if champ_actif is not None and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    noms[champ_actif] = noms[champ_actif][:-1]
                elif event.key in (pygame.K_RETURN, pygame.K_TAB):
                    champ_actif = None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                champ_actif = next((i for i, champ in enumerate(champs) if champ.collidepoint(event.pos)), None)

                for nombre, button in boutons_nombre.items():
                    if button.collidepoint(event.pos):
                        nb_joueurs = nombre

                for button, i, valeur in boutons_type:
                    if button.collidepoint(event.pos):
                        types[i] = valeur

                if commencer.collidepoint(event.pos):
                    return types[:nb_joueurs], noms[:nb_joueurs]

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
                    choix = choisir_joueurs(screen, fond, font)
                    if choix is not None:
                        ecran_principal(*choix)

                # "Enregistrer" et "Importer" ne font rien pour l'instant
                elif boutons["Quitter"].collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
