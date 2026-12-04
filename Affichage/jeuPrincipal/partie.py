import Execution.startGame as startGame
import Execution.endGame as endGame
from Objets.Domino import Domino
from Objets.Joueur import Joueur
from Execution.game import (can_play, can_draw, is_blocked, blocked_winners, count_points,
                            add_domino_to_game, verify_right, verify_left)
from Execution.pioche import drawDomino


class Partie:

    def __init__(self, nb_joueurs, joueurs=None):
        if nb_joueurs >= 2:
            joueurs, pioche = startGame.prepareGame(nb_joueurs, joueurs=joueurs)
        else:
            joueurs, pioche = startGame.prepareMainJoueur(nb_joueurs, joueurs=joueurs)

        self.joueurs = sorted(joueurs, key=lambda joueur: joueur.get_ordre())
        self.pioche = pioche
        self.plateau = []
        self.tour = 0
        self.en_attente = None
        self.terminee = False
        self.message = ""
        self.gagnant = None
        self.points_gagnes = 0
        self.scores = {joueur.get_number(): joueur.get_score() for joueur in self.joueurs}

    @classmethod
    def from_save(cls, donnees):
        def domino_from_data(valeurs):
            if valeurs is None:
                return None
            if (
                not isinstance(valeurs, list)
                or len(valeurs) != 2
                or not all(isinstance(valeur, int) for valeur in valeurs)
            ):
                raise ValueError("Domino invalide dans la sauvegarde.")
            return Domino(*valeurs)

        try:
            joueurs = []
            for donnees_joueur in donnees["joueurs"]:
                main = [
                    domino_from_data(valeurs)
                    for valeurs in donnees_joueur["main"]
                ]
                joueur = Joueur(
                    donnees_joueur["numero"],
                    donnees_joueur["ordre"],
                    domino_from_data(donnees_joueur["pieceForte"]),
                    domino_from_data(donnees_joueur["pieceFaible"]),
                    main,
                    donnees_joueur["score"],
                )
                joueur.name = donnees_joueur["name"]
                joueurs.append(joueur)

            if not joueurs or not 0 <= donnees["tour"] < len(joueurs):
                raise ValueError("Tour invalide dans la sauvegarde.")

            partie = cls.__new__(cls)
            partie.joueurs = joueurs
            partie.plateau = [
                domino_from_data(valeurs) for valeurs in donnees["plateau"]
            ]
            partie.pioche = [
                domino_from_data(valeurs) for valeurs in donnees["pioche"]
            ]
            partie.tour = donnees["tour"]
            partie.en_attente = None
            valeurs_attente = donnees["en_attente"]
            if valeurs_attente is not None:
                partie.en_attente = next(
                    (
                        domino
                        for domino in partie.joueurs[partie.tour].get_main()
                        if [domino.value1, domino.value2] == valeurs_attente
                    ),
                    None,
                )
                if partie.en_attente is None:
                    raise ValueError("Domino en attente absent de la main.")
            partie.terminee = donnees["partie_terminee"]
            partie.message = donnees["message"]
            numero_gagnant = donnees["gagnant"]
            partie.gagnant = next(
                (
                    joueur
                    for joueur in joueurs
                    if joueur.get_number() == numero_gagnant
                ),
                None,
            )
            partie.points_gagnes = donnees["points_gagnes"]
            partie.scores = {
                joueur.get_number(): joueur.get_score() for joueur in joueurs
            }
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("La sauvegarde de la partie est invalide.") from exc

        return partie

    @property
    def match_terminee(self):
        return any(joueur.get_score() >= 100 for joueur in self.joueurs)

    def terminer(self, gagnant, message):
        self.terminee = True
        self.message = message
        self.gagnant = gagnant

        if gagnant is None:
            self.scores = {joueur.get_number(): joueur.get_score() for joueur in self.joueurs}
        else:
            self.points_gagnes, self.scores = endGame.endGame(self.joueurs, gagnant)
            if self.match_terminee:
                self.message += f" Le joueur {gagnant.get_number()} atteint 100 points et gagne la partie."

    def joueur_courant(self):
        return self.joueurs[self.tour]

    def est_jouable(self, domino):
        if self.terminee:
            return False
        if len(self.plateau) == 0:
            return True
        return verify_right(domino, self.plateau)[0] or verify_left(domino, self.plateau)[0]

    def choisir(self, domino):
        if self.terminee:
            return

        self.en_attente = None

        if len(self.plateau) == 0:
            self.poser(domino, True, False)
            return

        debut_possible, inverser_debut = verify_right(domino, self.plateau)
        fin_possible, inverser_fin = verify_left(domino, self.plateau)

        if debut_possible and fin_possible:
            self.en_attente = domino
            self.message = "Où poser ce domino ?"
        elif debut_possible:
            self.poser(domino, True, inverser_debut)
        elif fin_possible:
            self.poser(domino, False, inverser_fin)
        else:
            self.message = "Ce domino ne peut pas être joué."

    def choisir_cote(self, au_debut):
        domino = self.en_attente
        verifier = verify_right if au_debut else verify_left
        inverser = verifier(domino, self.plateau)[1]
        self.poser(domino, au_debut, inverser)

    def poser(self, domino, au_debut, inverser):
        joueur = self.joueur_courant()
        add_domino_to_game(self.plateau, domino, joueur, au_debut, inverser)
        self.en_attente = None
        self.message = ""

        if len(joueur.get_main()) == 0:
            self.terminer(joueur, f"Le joueur {joueur.get_number()} a gagné !")
            return

        self.joueur_suivant()
        self.verifier_tour()

    def joueur_suivant(self):
        self.tour = (self.tour + 1) % len(self.joueurs)

    def peut_piocher(self):
        return not self.terminee and can_draw(self.joueur_courant(), self.plateau, self.pioche)

    def piocher(self):
        if not self.peut_piocher():
            return

        joueur = self.joueur_courant()
        domino = drawDomino(self.pioche)
        joueur.add_main(domino)
        self.en_attente = None
        self.message = f"Joueur {joueur.get_number()} a pioché le {domino.value1} | {domino.value2}."
        self.verifier_tour()

    def verifier_tour(self):
        if is_blocked(self.joueurs, self.plateau, self.pioche):
            self.terminer_bloquee()
            return

        passes = []
        while not can_play(self.joueur_courant(), self.plateau, self.pioche):
            passes.append(str(self.joueur_courant().get_number()))
            self.joueur_suivant()

        if len(passes) == 1:
            self.message = f"{self.message} Le joueur {passes[0]} passe son tour.".strip()
        elif passes:
            self.message = f"{self.message} Les joueurs {', '.join(passes)} passent leur tour.".strip()

    def terminer_bloquee(self):
        gagnants = blocked_winners(self.joueurs)
        numeros = " et ".join(str(joueur.get_number()) for joueur in gagnants)
        points = count_points(gagnants[0])

        if len(gagnants) == 1:
            self.terminer(gagnants[0], f"Partie bloquée : le joueur {numeros} gagne avec {points} points.")
        else:
            self.terminer(None, f"Partie bloquée : égalité entre les joueurs {numeros} ({points} points).")
