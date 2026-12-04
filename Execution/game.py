import Execution.affichageTextuel as affichageTextuel
from Execution.pioche import drawDomino
import Execution.endGame as endGame

# Indique si le joueur a au moins un domino qu'il peut poser
def has_playable(joueur, jeu):
    if len(jeu) == 0:
        return True
    for domino in joueur.get_main():
        if (domino.value1 == jeu[0].value1 or domino.value2 == jeu[0].value1 or
            domino.value1 == jeu[-1].value2 or domino.value2 == jeu[-1].value2):
            return True
    return False

# On ne pioche que si on ne peut pas jouer
def can_draw(joueur, jeu, pioche):
    return len(pioche) > 0 and not has_playable(joueur, jeu)

# Le joueur peut agir s'il peut poser un domino ou piocher
def can_play(joueur, jeu, pioche):
    return has_playable(joueur, jeu) or len(pioche) > 0

# La partie est bloquée quand plus personne ne peut jouer ni piocher
def is_blocked(players, jeu, pioche):
    return not any(can_play(joueur, jeu, pioche) for joueur in players)

# Nombre de points restant dans la main d'un joueur
def count_points(joueur):
    return sum(domino.value1 + domino.value2 for domino in joueur.get_main())

# Partie bloquée : les joueurs qui ont le moins de points (plusieurs si égalité)
def blocked_winners(players):
    minimum = min(count_points(joueur) for joueur in players)
    return [joueur for joueur in players if count_points(joueur) == minimum]

def add_domino_to_game(jeu, domino_choisi, joueur, first, need_invert=False):
    if need_invert:
        domino_choisi.inverser()
    if first:
        jeu.insert(0, domino_choisi)
    else:
        jeu.append(domino_choisi)
    joueur.remove_main(domino_choisi)

def verify_right(domino_choisi, jeu):
    if(domino_choisi.value2 == jeu[0].value1):
        return True, False
    elif(domino_choisi.value1 == jeu[0].value1):
        return True, True
    return False, False

def verify_left(domino_choisi, jeu):
    if(domino_choisi.value1 == jeu[-1].value2):
        return True, False
    elif(domino_choisi.value2 == jeu[-1].value2):
        return True, True
    return False, False

def arround_player(player, pioche, jeu):
    print("Voici le jeu actuel: ")
    print("  ".join(str(domino) for domino in jeu))    
    print(player.afficher())
    print("Choisissez un domino à jouer (entrez l'index affiché dessous) ou -1 pour piocher :")
    while True:
        try:
            index = int(input())
        except ValueError:
            print("Veuillez entrer un nombre.")
            continue

        if index == -1:
            if not can_draw(player, jeu, pioche):
                print("Vous ne pouvez piocher que si vous ne pouvez pas jouer.")
                continue
            player.add_main(drawDomino(pioche))
            if can_play(player, jeu, pioche):
                arround_player(player, pioche, jeu)
            else:
                print("La pioche est vide, vous passez votre tour.")
            return
        if 0 <= index < len(player.get_main()):
            break
        print(
            f"Index invalide. Entrez un index entre 0 et "
            f"{len(player.get_main()) - 1}, ou -1 pour piocher."
        )

    domino_choisi = player.get_main()[index]
    if(len(jeu) == 0):
        add_domino_to_game(jeu, domino_choisi, player, first=True)
    else:
        right_valid, right_invert = verify_right(domino_choisi, jeu)
        left_valid, left_invert = verify_left(domino_choisi, jeu)
        if right_valid and left_valid:
            print("Le domino choisi peut être joué à gauche ou à droite. Où voulez-vous le jouer ? (gauche/droite)")
            while True:
                choix = input().lower()
                if choix == "gauche":
                    add_domino_to_game(jeu, domino_choisi, player, True, right_invert)
                    break
                elif choix == "droite":
                    add_domino_to_game(jeu, domino_choisi, player, False, left_invert)
                    break
                else:
                    print("Veuillez entrer 'gauche' ou 'droite'.")
        elif right_valid:
            add_domino_to_game(jeu, domino_choisi, player, True, right_invert)
        elif left_valid:
            add_domino_to_game(jeu, domino_choisi, player, False, left_invert)
        else:
            print("Le domino choisi ne peut pas être joué. Veuillez réessayer.")
            arround_player(player, pioche, jeu)

def play_game(players, pioche):
    win = False
    winner = None
    jeu = []

    while not win:
        for joueur in players:
            if is_blocked(players, jeu, pioche):
                gagnants = blocked_winners(players)
                numeros = ", ".join(str(j.get_number()) for j in gagnants)
                print("Partie bloquée. Gagnant(s) avec le moins de points : joueur " + numeros)
                if len(gagnants) == 1:
                    winner = gagnants[0]
                win = True
                break
            if(can_play(joueur, jeu, pioche)):
                print("C'est au tour du joueur " + str(joueur.get_number()) + " de jouer.")
                # Logique de jeu pour le joueur actuel
                arround_player(joueur, pioche, jeu)
            else:
                print("Le joueur " + str(joueur.get_number()) + " passe son tour.")
            if len(joueur.get_main()) == 0:
                print("Le joueur " + str(joueur.get_number()) + " a gagné !")
                win = True
                winner = joueur
                break

        if win and winner is not None:
            endGame.endGame(players, winner)
