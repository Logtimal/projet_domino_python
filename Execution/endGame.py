def endGame(players, winner):
    if not any(player is winner for player in players):
        raise ValueError("Le joueur gagnant doit faire partie de la partie.")

    points_gagnes = sum(
        domino.value1 + domino.value2
        for player in players
        if player is not winner
        for domino in player.get_main()
    )

    winner.set_score(winner.get_score() + points_gagnes)
    scores = {player.get_number(): player.get_score() for player in players}

    return points_gagnes, scores
