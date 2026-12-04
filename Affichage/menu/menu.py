import pygame
import sys
from jeuPrincipal.ecranPrincipal import ecran_principal
from bouton import dessiner_bouton
from constantes import LARGEUR, HAUTEUR, FOND_BORDS, FOND_CENTRE, OR_LAITON

BOUTONS = [
    "Nouvelle partie",
    "Enregistrer",
    "Importer",
    "Quitter",
]


# Crée le fond du menu : un dégradé du centre vers les bords
def creer_fond_menu():

    # Dessiné en petit puis agrandi, ce qui lisse le dégradé
    petit = pygame.Surface((LARGEUR // 4, HAUTEUR // 4))
    centre = petit.get_rect().center
    rayon_max = int((centre[0] ** 2 + centre[1] ** 2) ** 0.5) + 1

    for rayon in range(rayon_max, 0, -1):
        couleur = pygame.Color(*FOND_CENTRE).lerp(FOND_BORDS, rayon / rayon_max)
        pygame.draw.circle(petit, couleur, centre, rayon)

    return pygame.transform.smoothscale(petit, (LARGEUR, HAUTEUR))


# Demande le nombre de joueurs, retourne None si on revient au menu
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

                # "Enregistrer" et "Importer" ne font rien pour l'instant
                elif boutons["Quitter"].collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
