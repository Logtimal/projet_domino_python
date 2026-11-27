import Execution.startGame as startGame
import Execution.game as game
joueurs, pioche = startGame.prepareGame()

game.play_game(joueurs, pioche)

# Affichage de la main de chaque joueur
for joueur in joueurs:
    joueur.afficher()