
import Execution.pioche as pioche
import random
import Objets.Joueur as Joueur


# Fonction qui build la main des joueurs
def prepareMainJoueur(nb_joueurs=2, joueurs=None):
    piocheGlob = pioche.buildPioche()
    if joueurs is None:
        joueurs = []
        for i in range(nb_joueurs):
            joueurs.append(Joueur.Joueur(i + 1, i, [], [], []))
            print("Joueur " + str(i + 1) + ", quel est votre nom ? ")
            joueurs[i].name = str(input())
    else:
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
    

# Fonction qui détermine l'ordre de jeu
def prepareGame(nb_joueurs=2, joueurs=None):
    joueurs, piocheGlob = prepareMainJoueur(nb_joueurs, joueurs)
    if (joueurs[0].pieceForte.__lt__(joueurs[1].pieceForte)) :
        joueurs[1].set_ordre(0)
        joueurs[0].set_ordre(1)

    elif (joueurs[0].pieceForte.__gt__(joueurs[1].pieceForte)) :
        joueurs[0].set_ordre(0)
        joueurs[1].set_ordre(1)

    else :
        if (joueurs[0].pieceFaible.__lt__(joueurs[1].pieceFaible)) :
            joueurs[0].set_ordre(0)
            joueurs[1].set_ordre(1)

        elif (joueurs[0].pieceFaible.__gt__(joueurs[1].pieceFaible)) :
            joueurs[1].set_ordre(0)
            joueurs[0].set_ordre(1)
        
    return joueurs, piocheGlob
        



