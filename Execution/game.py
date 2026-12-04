import random
import Execution.ia as ia
from Execution.pioche import drawDomino

# Résultats possibles de jouer_domino
POSE = "pose"
CHOISIR_COTE = "choisir_cote"
IMPOSSIBLE = "impossible"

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

# ---------- Déroulement d'une partie, utilisé par l'interface ----------

# Le joueur dont c'est le tour (tour = 0, 1, 2... quel que soit le nombre de joueurs)
def joueur_au_tour(players, tour):
    ordonnes = sorted(players, key=lambda joueur: joueur.get_ordre())
    return ordonnes[tour % len(ordonnes)]

# Côtés où le domino peut aller : {True (gauche) ou False (droite): faut-il l'inverser}
def coups_possibles(domino, jeu):
    if len(jeu) == 0:
        return {True: False}
    coups = {}
    for first, verifier in ((True, verify_right), (False, verify_left)):
        valide, inverser = verifier(domino, jeu)
        if valide:
            coups[first] = inverser
    return coups

# Pose le domino. first vaut None tant que le joueur n'a pas choisi de côté
def jouer_domino(joueur, jeu, domino, first=None):
    coups = coups_possibles(domino, jeu)
    if first is None:
        if len(coups) == 2:
            return CHOISIR_COTE
        first = next(iter(coups), None)
    if first not in coups:
        return IMPOSSIBLE
    add_domino_to_game(jeu, domino, joueur, first, coups[first])
    return POSE

# Retourne le domino pioché, ou None si le joueur n'a pas le droit de piocher
def piocher(joueur, jeu, pioche):
    if not can_draw(joueur, jeu, pioche):
        return None
    domino = drawDomino(pioche)
    joueur.add_main(domino)
    return domino

# Une action de l'IA : elle pose un domino (retourne None) ou pioche (retourne le domino)
def jouer_ia(joueur, jeu, pioche):
    domino = ia.choisir_domino_facile(joueur.get_main(), lambda d: coups_possibles(d, jeu))
    if domino is None:
        return piocher(joueur, jeu, pioche)
    if jouer_domino(joueur, jeu, domino) == CHOISIR_COTE:
        jouer_domino(joueur, jeu, domino, random.choice((True, False)))
    return None

# None si la partie continue, sinon la liste des gagnants (plusieurs si égalité)
def fin_de_partie(players, jeu, pioche):
    for joueur in players:
        if len(joueur.get_main()) == 0:
            return [joueur]
    if is_blocked(players, jeu, pioche):
        return blocked_winners(players)
    return None
