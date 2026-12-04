
import Execution.pioche as pioche
import random
import Objets.Joueur as Joueur


# Fonction qui build la main des joueurs
def prepareMainJoueur(nb_joueurs=2, demander_noms=False):
    piocheGlob = pioche.buildPioche()
    joueurs = []
    for i in range(nb_joueurs):
        joueurs.append(Joueur.Joueur(i + 1, i, [], [], []))
        if demander_noms:
            print("Joueur " + str(i + 1) + ", quel est votre nom ? ")
            joueurs[i].name=str(input())
        for j in range(7):
            piece = pioche.drawDomino(piocheGlob)
            joueurs[i].add_main(piece)
            if piece.__gt__(joueurs[i].pieceForte):
                joueurs[i].set_pieceForte(piece)
            if piece.__lt__(joueurs[i].pieceFaible):
                joueurs[i].set_pieceFaible(piece)

    return joueurs, piocheGlob
    

# Fonction qui détermine l'ordre de jeu
def prepareGame(nb_joueurs=2, demander_noms=False):
    joueurs, piocheGlob = prepareMainJoueur(nb_joueurs, demander_noms)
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
        



