import os
import sys

# Les fichiers du dossier Affichage s'importent entre eux depuis ce dossier
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Affichage"))

from menu.menu import start_menu


if __name__ == "__main__":
    start_menu()
