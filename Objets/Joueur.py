import Execution.affichageTextuel as affichageTextuel


class Joueur:
    def __init__(self, name, ordre, pieceForte, pieceFaible, main, score=0):
        self.number = name
        self.name = name
        self.ordre = ordre
        self.pieceForte = pieceForte
        self.pieceFaible = pieceFaible
        self.main = main
        self.score = score

    # Méthode qui dessine la main du joueur dans le terminal
    def afficher(self):
        print(f"{self.name} avec la main :")
        affichageTextuel.afficherMain(self.main)

    # Forme courte utilisée par print(joueur) et par l'affichage d'une liste
    def __repr__(self):
        return f"{self.name} voici votre main: {self.main}"

    def get_number(self):
        return self.number

    def get_name(self):
        return self.name

    def set_ordre(self, num):
        self.ordre = num

    def get_ordre(self):
        return self.ordre

    def get_main(self):
        return self.main

    def get_pieceForte(self):
        return self.pieceForte

    def set_pieceForte(self, piece):
        self.pieceForte = piece

    def get_pieceFaible(self):
        return self.pieceFaible

    def set_pieceFaible(self, piece):
        self.pieceFaible = piece

    def get_score(self):
        return self.score

    def set_score(self, score):
        self.score = score

    def str_main(self):
        if not self.main:
            return f"Main de {self.name}:\n(main vide)"

        dominos = [str(domino) for domino in self.main]
        indices = [str(index) for index in range(len(dominos))]
        largeurs = [
            max(len(domino), len(index))
            for domino, index in zip(dominos, indices)
        ]
        ligne_dominos = " ".join(
            domino.center(largeur)
            for domino, largeur in zip(dominos, largeurs)
        )
        ligne_indices = " ".join(
            index.center(largeur)
            for index, largeur in zip(indices, largeurs)
        )
        return f"Main de {self.name}:\n{ligne_dominos}\n{ligne_indices}"

    def add_main(self, piece):
        if len(self.main)==0:
            self.set_pieceForte(piece)
            self.set_pieceFaible(piece)
        self.main.append(piece)

    def remove_main(self, piece):
        self.main.remove(piece)