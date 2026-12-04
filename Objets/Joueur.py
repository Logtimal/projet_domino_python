import Execution.ia as ia


class Joueur:
    def __init__(self, name, ordre, pieceForte, pieceFaible, main, score=0):
        self.number = name
        self.name = f"Joueur {name}"
        self.ordre = ordre
        self.pieceForte = pieceForte
        self.pieceFaible = pieceFaible
        self.main = main
        self.score = score
        self.type = ia.HUMAIN

    def est_ia(self):
        return self.type != ia.HUMAIN

    # Forme courte utilisée par print(joueur) et par l'affichage d'une liste
    def __repr__(self):
        return f"{self.name} voici votre main: {self.main}"

    def get_number(self):
        return self.number

    def get_name(self):
        return self.name

    # Un nom vide laisse le nom par défaut
    def set_name(self, name):
        if name.strip():
            self.name = name.strip()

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

    def add_main(self, piece):
        if len(self.main)==0:
            self.set_pieceForte(piece)
            self.set_pieceFaible(piece)
        self.main.append(piece)

    def remove_main(self, piece):
        self.main.remove(piece)