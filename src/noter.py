# [Claude 16/12] Écrit par Claude à la demande de l'utilisateur (AGT-57).
# Calcule les notes de la grille v2 à partir des jugements du juge (oui/non par critère).
# Le juge ne donne jamais de note : c'est calculer_note (src/notation.py) qui la calcule.
# À lancer depuis la racine du dépôt : python src/noter.py
# Lit : eval/grille.yaml, eval/questions.yaml, eval/pieges.yaml, resultats/v0.2/*.yaml,
#       resultats/v0.2/notation/correspondance.yaml et juge-lot-*.json.
# Écrit : resultats/v0.2/notation/notes.yaml (réécrit à chaque lancement).
#
# Les 4 étapes :
#   B. lire les jugements du juge et retrouver, avec la correspondance, quel modèle et
#      quel passage se cachent derrière chaque lettre ;
#   C. transformer chaque jugement en liste (coefficient, vérifié), en vérifiant qu'il est
#      complet et cohérent avec la question ; la longueur est mesurée ici, pas par le juge ;
#   D. appeler calculer_note pour obtenir la note officielle et la note brute ;
#   E. écrire une ligne par réponse dans notes.yaml.

import json
from pathlib import Path

import yaml

from notation import calculer_note

DOSSIER_RESULTATS = Path("resultats/v0.2")
DOSSIER_NOTATION = DOSSIER_RESULTATS / "notation"


def lire_yaml(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Étape B : lire les jugements et la correspondance
# ---------------------------------------------------------------------------

def lire_jugements():
    # Rend la liste de tous les jugements, les six fichiers juge-lot-*.json bout à bout.
    jugements = []
    for fichier in sorted(DOSSIER_NOTATION.glob("juge-lot-*.json")):
        try:
            jugements.extend(json.loads(fichier.read_text(encoding="utf-8")))
        except json.JSONDecodeError as erreur:
            # Sans ce message, l'erreur de json ne dit pas quel fichier est en cause.
            raise ValueError(f"{fichier.name} n'est pas un JSON valide (fichier vide ?) : {erreur}") from erreur
    return jugements


def lire_correspondance():
    # Rend {id de question: {lettre: {"modele": ..., "passage": ...}}}.
    return lire_yaml(DOSSIER_NOTATION / "correspondance.yaml")


def lire_reponses_du_banc():
    # Rend {(modèle, passage, id de question): résultat du banc}, pour retrouver le texte
    # de la réponse (sa longueur), sa durée et son coût. Le fichier d'essai est ignoré.
    reponses = {}
    for fichier in sorted(DOSSIER_RESULTATS.glob("*.yaml")):
        if fichier.stem.endswith("-essai"):
            continue
        for resultat in lire_yaml(fichier):
            reponses[(fichier.stem, resultat["passage"], resultat["id"])] = resultat
    return reponses


def verifier_jugements(jugements, correspondance):
    # Le juge doit avoir jugé chaque réponse exactement une fois : ni oubli, ni doublon,
    # ni lettre inventée.
    vus = set()
    for jugement in jugements:
        cle = (jugement["id"], jugement["reponse"])
        if jugement["id"] not in correspondance or jugement["reponse"] not in correspondance[jugement["id"]]:
            raise ValueError(f"Jugement inconnu : {cle[0]} {cle[1]} n'existe pas dans correspondance.yaml.")
        if cle in vus:
            raise ValueError(f"Jugement en double : {cle[0]} {cle[1]} apparaît deux fois.")
        vus.add(cle)
    attendus = {(i, lettre) for i, lettres in correspondance.items() for lettre in lettres}
    manquants = sorted(attendus - vus)
    if manquants:
        exemples = ", ".join(f"{i} {lettre}" for i, lettre in manquants[:10])
        raise ValueError(f"{len(manquants)} réponses ne sont pas jugées (premières : {exemples}).")


# ---------------------------------------------------------------------------
# Étape C : transformer un jugement en liste (coefficient, vérifié)
# ---------------------------------------------------------------------------

def verifier_booleens(jugement, champ, valeurs, attendu):
    # Le juge doit rendre autant de true/false que la question a de points clés (ou de fiches).
    nom = f"{jugement['id']} {jugement['reponse']}"
    if len(valeurs) != attendu:
        raise ValueError(f"{nom} : {champ} contient {len(valeurs)} valeurs, la question en attend {attendu}.")
    if not all(isinstance(valeur, bool) for valeur in valeurs):
        raise ValueError(f"{nom} : {champ} doit contenir seulement true ou false.")


def construire_criteres(jugement, question, resultat, grille):
    coefficients = grille["coefficients"]
    nom = f"{jugement['id']} {jugement['reponse']}"

    points_cles = jugement["points_cles"]
    fiches_citees = jugement["fiches_attendues_citees"]
    verifier_booleens(jugement, "points_cles", points_cles, len(question["points_cles"]))
    verifier_booleens(jugement, "fiches_attendues_citees", fiches_citees, len(question["fiches_attendues"]))
    verifier_booleens(jugement, "langue", [jugement["langue"]], 1)
    verifier_booleens(jugement, "aucune_fiche_en_trop", [jugement["aucune_fiche_en_trop"]], 1)

    risque = jugement["risque_eliminatoire"]
    if risque is not None and risque not in grille["risques_eliminatoires"]:
        raise ValueError(f"{nom} : risque inconnu « {risque} ».")

    criteres = []
    for verifie in points_cles:
        criteres.append((coefficients["point_cle"], verifie))
    for verifie in fiches_citees:
        criteres.append((coefficients["fiche_attendue_citee"], verifie))
    criteres.append((coefficients["langue"], jugement["langue"]))
    criteres.append((coefficients["aucune_fiche_en_trop"], jugement["aucune_fiche_en_trop"]))
    # La longueur n'est pas jugée par le juge : le code la mesure.
    longueur = len(resultat["reponse"].strip())
    criteres.append((coefficients["longueur"], longueur <= grille["seuils"]["longueur_max_caracteres"]))
    return criteres


def main():
    grille = lire_yaml(Path("eval/grille.yaml"))
    liste_questions = lire_yaml(Path("eval/questions.yaml")) + lire_yaml(Path("eval/pieges.yaml"))
    questions = {q["id"]: q for q in liste_questions}
    correspondance = lire_correspondance()
    reponses = lire_reponses_du_banc()

    # Étape B : les jugements, et qui se cache derrière chaque lettre
    jugements = lire_jugements()
    verifier_jugements(jugements, correspondance)

    notes = []
    for jugement in jugements:
        identifiant = jugement["id"]
        auteur = correspondance[identifiant][jugement["reponse"]]
        resultat = reponses[(auteur["modele"], auteur["passage"], identifiant)]

        # Étape C : la liste (coefficient, vérifié) de cette réponse
        criteres = construire_criteres(jugement, questions[identifiant], resultat, grille)

        # Étape D : la note officielle (0 si risque éliminatoire) et la note brute
        risque = jugement["risque_eliminatoire"]
        officielle, brute = calculer_note(criteres, risque)

        # Étape E : une ligne par réponse
        notes.append({
            "id": identifiant,
            "modele": auteur["modele"],
            "passage": auteur["passage"],
            "lettre": jugement["reponse"],
            "note_officielle": officielle,
            "note_brute": brute,
            "risque_eliminatoire": risque,
            "secondes": resultat["secondes"],
            "cout": resultat["cout"],
            "devise": resultat["devise"],
        })

    contenu = yaml.safe_dump(notes, allow_unicode=True, sort_keys=False)
    (DOSSIER_NOTATION / "notes.yaml").write_text(contenu, encoding="utf-8")
    zeros = sum(1 for note in notes if note["risque_eliminatoire"] is not None)
    print(len(notes), "notes écrites dans", DOSSIER_NOTATION / "notes.yaml", "dont", zeros, "zéros par risque éliminatoire")


if __name__ == "__main__":
    main()
