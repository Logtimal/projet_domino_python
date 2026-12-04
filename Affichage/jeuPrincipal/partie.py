import Execution.game as game
import Execution.startGame as startGame
import Execution.endGame as endGame


# État d'une partie à l'écran. Les règles et les tours viennent de Execution.game
class Partie:

    # types : un élément par joueur (joueur 1 en premier), humain ou IA
    def __init__(self, types, noms=None):
        self.joueurs, self.pioche = startGame.prepareGame(len(types), types=types, noms=noms)
        self.plateau = []
        self.tour = 0
        self.en_attente = None
        self.terminee = False
        self.message = ""
        self.gagnant = None
        self.points_gagnes = 0
        self.scores = {}

    def terminer(self, gagnant, message):
        self.terminee = True
        self.message = message
        self.gagnant = gagnant

        if gagnant is None:
            self.scores = endGame.load_scores()
        else:
            self.points_gagnes, self.scores = endGame.endGame(self.joueurs, gagnant)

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
