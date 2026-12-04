
import Execution.ia as ia
import Execution.pioche as pioche
import random
import Objets.Joueur as Joueur


# Fonction qui build la main des joueurs
# types : un élément par joueur (humain ou IA), tous humains si None
# noms : noms saisis dans l'interface
# joueurs : ceux de la manche précédente, qui gardent nom, type et score
def prepareMainJoueur(nb_joueurs=2, types=None, noms=None, joueurs=None):
    piocheGlob = pioche.buildPioche()
    if joueurs is None:
        joueurs = []
        for i in range(nb_joueurs):
            joueurs.append(Joueur.Joueur(i + 1, i, [], [], []))
            if types is not None:
                joueurs[i].type = types[i]
            if noms is not None:
                joueurs[i].set_name(noms[i])
    else:
        # remis dans l'ordre des places
        joueurs = sorted(joueurs, key=lambda joueur: joueur.get_number())
        for joueur in joueurs:
            joueur.get_main().clear()

    for joueur in joueurs:
        for _ in range(7):
            piece = pioche.drawDomino(piocheGlob)
            joueur.add_main(piece)
            if piece.__gt__(joueur.get_pieceForte()):
                joueur.set_pieceForte(piece)
            if piece.__lt__(joueur.get_pieceFaible()):
                joueur.set_pieceFaible(piece)

    return joueurs, piocheGlob


# Plus forte pièce d'abord ; à égalité, la plus petite pièce faible
def cle_ordre(joueur):
    forte, faible = joueur.get_pieceForte(), joueur.get_pieceFaible()
    return (-(forte.value1 + forte.value2), faible.value1 + faible.value2)

# Fonction qui détermine l'ordre de jeu (0 commence), de 1 à 4 joueurs :
# le plus fort commence, puis on suit les places (1, 2, 3, 4)
def prepareGame(nb_joueurs=2, types=None, noms=None, joueurs=None):
    joueurs, piocheGlob = prepareMainJoueur(nb_joueurs, types, noms, joueurs)
    premier = joueurs.index(min(joueurs, key=cle_ordre))
    for place, joueur in enumerate(joueurs):
        joueur.set_ordre((place - premier) % len(joueurs))
    return joueurs, piocheGlob
