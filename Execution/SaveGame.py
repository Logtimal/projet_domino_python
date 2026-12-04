from datetime import datetime
import json
from pathlib import Path


DOSSIER_SAUVEGARDE = Path(__file__).resolve().parents[1] / "sauvegarde"


def _domino_to_data(domino):
    if domino is None:
        return None
    return [domino.value1, domino.value2]


def save_game(partie):
    DOSSIER_SAUVEGARDE.mkdir(parents=True, exist_ok=True)

    donnees = {
        "version": 1,
        "joueurs": [
            {
                "name": joueur.get_name(),
                "numero": joueur.get_number(),
                "ordre": joueur.get_ordre(),
                "score": joueur.get_score(),
                "type": joueur.type,
                "main": [
                    _domino_to_data(domino) for domino in joueur.get_main()
                ],
                "pieceForte": _domino_to_data(joueur.get_pieceForte()),
                "pieceFaible": _domino_to_data(joueur.get_pieceFaible()),
            }
            for joueur in partie.joueurs
        ],
        "plateau": [_domino_to_data(domino) for domino in partie.plateau],
        "pioche": [_domino_to_data(domino) for domino in partie.pioche],
        "tour": partie.tour % len(partie.joueurs),
        "en_attente": _domino_to_data(partie.en_attente),
        "partie_terminee": partie.terminee,
        "message": partie.message,
        "gagnant": (
            partie.gagnant.get_number() if partie.gagnant is not None else None
        ),
        "points_gagnes": partie.points_gagnes,
    }

    contenu = json.dumps(donnees, ensure_ascii=False, indent=2)
    horodatage = datetime.now().strftime("%H%M%S")
    suffixe = 0

    while True:
        suffixe_fichier = f"_{suffixe}" if suffixe else ""
        chemin = DOSSIER_SAUVEGARDE / (
            f"domino_{horodatage}{suffixe_fichier}.json"
        )
        try:
            with chemin.open("x", encoding="utf-8") as fichier:
                fichier.write(contenu)
                fichier.write("\n")
        except FileExistsError:
            suffixe += 1
            continue
        return chemin


def list_saved_games():
    if not DOSSIER_SAUVEGARDE.exists():
        return []
    return sorted(
        DOSSIER_SAUVEGARDE.glob("domino_*.json"),
        key=lambda chemin: chemin.stat().st_mtime,
        reverse=True,
    )


def load_game(chemin):
    with chemin.open("r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    required_keys = {
        "version",
        "joueurs",
        "plateau",
        "pioche",
        "tour",
        "en_attente",
        "partie_terminee",
        "message",
        "gagnant",
        "points_gagnes",
    }
    if not isinstance(donnees, dict) or not required_keys.issubset(donnees):
        raise ValueError("Format de sauvegarde invalide.")
    if donnees["version"] != 1:
        raise ValueError("Version de sauvegarde non prise en charge.")

    return donnees
