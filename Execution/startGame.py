
import Execution.ia as ia
import Execution.pioche as pioche
import random
import Objets.Joueur as Joueur


# Fonction qui build la main des joueurs
# types : un élément par joueur (humain ou IA), tous humains si None
# noms : noms saisis dans l'interface
def prepareMainJoueur(nb_joueurs=2, types=None, noms=None):
    piocheGlob = pioche.buildPioche()
    joueurs = []
    for i in range(nb_joueurs):
        joueurs.append(Joueur.Joueur(i + 1, i, [], [], []))
        if types is not None:
            joueurs[i].type = types[i]
        if noms is not None:
            joueurs[i].set_name(noms[i])
        for j in range(7):
            piece = pioche.drawDomino(piocheGlob)
            joueurs[i].add_main(piece)
            if piece.__gt__(joueurs[i].pieceForte):
                joueurs[i].set_pieceForte(piece)
            if piece.__lt__(joueurs[i].pieceFaible):
                joueurs[i].set_pieceFaible(piece)

    return joueurs, piocheGlob
    

# Plus forte pièce d'abord ; à égalité, la plus petite pièce faible
def cle_ordre(joueur):
    forte, faible = joueur.get_pieceForte(), joueur.get_pieceFaible()
    return (-(forte.value1 + forte.value2), faible.value1 + faible.value2)

# Fonction qui détermine l'ordre de jeu (0 commence), de 1 à 4 joueurs :
# le plus fort commence, puis on suit les places (1, 2, 3, 4)
def prepareGame(nb_joueurs=2, types=None, noms=None):
    joueurs, piocheGlob = prepareMainJoueur(nb_joueurs, types, noms)
    premier = joueurs.index(min(joueurs, key=cle_ordre))
    for place, joueur in enumerate(joueurs):
        joueur.set_ordre((place - premier) % len(joueurs))
    return joueurs, piocheGlob
