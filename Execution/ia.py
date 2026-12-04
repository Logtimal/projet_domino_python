import random

HUMAIN = "humain"
IA_FACILE = "ia_facile"
IA_DIFFICILE = "ia_difficile"  # pas encore codée


# un domino au hasard parmi les jouables
def choisir_domino_facile(main, est_jouable):
    jouables = [domino for domino in main if est_jouable(domino)]
    if not jouables:
        return None
    return random.choice(jouables)
