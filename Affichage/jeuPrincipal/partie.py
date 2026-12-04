import Execution.game as game
import Execution.startGame as startGame
import Execution.endGame as endGame
from Objets.Domino import Domino
from Objets.Joueur import Joueur
import Execution.ia as ia


# État d'une partie à l'écran. Les règles et les tours viennent de Execution.game
class Partie:

    # types : un élément par joueur (joueur 1 en premier), humain ou IA
    # joueurs : ceux de la manche précédente (manche suivante)
    def __init__(self, types=None, noms=None, joueurs=None):
        nb_joueurs = len(joueurs if joueurs is not None else types)
        self.joueurs, self.pioche = startGame.prepareGame(nb_joueurs, types=types, noms=noms, joueurs=joueurs)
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
                joueur.type = donnees_joueur.get("type", ia.HUMAIN)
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
                        for domino in partie.joueur_courant().get_main()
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
                self.message += f" {gagnant.get_name()} atteint 100 points et gagne la partie."

    def joueur_courant(self):
        return game.joueur_au_tour(self.joueurs, self.tour)

    def est_ia(self, joueur):
        return joueur.est_ia()

    # Une seule action par appel (poser ou piocher), pour qu'on voie l'IA jouer
    def jouer_ia(self):
        joueur = self.joueur_courant()
        if self.terminee or not joueur.est_ia():
            return

        if game.jouer_ia(joueur, self.plateau, self.pioche) is None:
            self.apres_pose()
        else:
            # On ne dévoile pas le domino pioché par l'IA
            self.message = f"{joueur.get_name()} (IA) a pioché."
            self.verifier_tour()

    def est_jouable(self, domino):
        return not self.terminee and bool(game.coups_possibles(domino, self.plateau))

    def choisir(self, domino):
        if self.terminee:
            return

        self.en_attente = None
        resultat = game.jouer_domino(self.joueur_courant(), self.plateau, domino)

        if resultat == game.CHOISIR_COTE:
            self.en_attente = domino
            self.message = "Où poser ce domino ?"
        elif resultat == game.IMPOSSIBLE:
            self.message = "Ce domino ne peut pas être joué."
        else:
            self.apres_pose()

    def choisir_cote(self, au_debut):
        if game.jouer_domino(self.joueur_courant(), self.plateau, self.en_attente, au_debut) == game.POSE:
            self.apres_pose()

    def apres_pose(self):
        self.en_attente = None
        self.message = ""
        self.tour += 1
        self.verifier_tour()

    def peut_piocher(self):
        return not self.terminee and game.can_draw(self.joueur_courant(), self.plateau, self.pioche)

    def piocher(self):
        if self.terminee:
            return

        joueur = self.joueur_courant()
        domino = game.piocher(joueur, self.plateau, self.pioche)
        if domino is None:
            return

        self.en_attente = None
        self.message = f"{joueur.get_name()} a pioché le {domino.value1} | {domino.value2}."
        self.verifier_tour()

    def verifier_tour(self):
        gagnants = game.fin_de_partie(self.joueurs, self.plateau, self.pioche)
        if gagnants is not None:
            self.annoncer_fin(gagnants)
            return

        passes = []
        while not game.can_play(self.joueur_courant(), self.plateau, self.pioche):
            passes.append(self.joueur_courant().get_name())
            self.tour += 1

        if len(passes) == 1:
            self.message = f"{self.message} {passes[0]} passe son tour.".strip()
        elif passes:
            self.message = f"{self.message} {', '.join(passes)} passent leur tour.".strip()

    def annoncer_fin(self, gagnants):
        noms = " et ".join(joueur.get_name() for joueur in gagnants)
        points = game.count_points(gagnants[0])

        if len(gagnants) > 1:
            self.terminer(None, f"Partie bloquée : égalité entre {noms} ({points} points).")
        elif len(gagnants[0].get_main()) == 0:
            self.terminer(gagnants[0], f"{noms} a gagné !")
        else:
            self.terminer(gagnants[0], f"Partie bloquée : {noms} gagne avec {points} points.")
