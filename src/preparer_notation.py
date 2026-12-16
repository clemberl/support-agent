# [Claude 16/12] Réécrit par Claude à la demande de l'utilisateur (AGT-57), pour la grille v2.
# Prépare la notation à l'aveugle : les réponses de resultats/v0.2/ (3 passages par modèle)
# sont mélangées, et le nom du modèle et le numéro du passage sont remplacés par une lettre.
# À lancer depuis la racine du dépôt : python src/preparer_notation.py
# Attention : relancer réécrit les lots et correspondance.yaml (le mélange est le même,
# grâce à la graine). Les autres fichiers du dossier resultats/v0.2/notation/ ne sont pas touchés.

import random
import string
from pathlib import Path

import yaml

DOSSIER_RESULTATS = Path("resultats/v0.2")
DOSSIER_NOTATION = DOSSIER_RESULTATS / "notation"
# Une "graine" fixe : le mélange est le même à chaque lancement.
GRAINE = 2026
# Nombre de questions par lot, c'est-à-dire par collage dans le juge.
QUESTIONS_PAR_LOT = 4
# Placés en tête de chaque lot : la consigne du juge, puis la base de connaissances.
CONSIGNE_JUGE = Path("eval/consigne-juge.md")
DOSSIER_BASE = Path("kb")


def lire_yaml(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def lire_reponses():
    # Rend {id de question: [(nom du modèle, passage, résultat), ...]}.
    # Les fichiers d'essai (Haiku-essai.yaml) sont ignorés.
    reponses = {}
    for fichier in sorted(DOSSIER_RESULTATS.glob("*.yaml")):
        if fichier.stem.endswith("-essai"):
            continue
        for resultat in lire_yaml(fichier):
            # setdefault crée la liste de la question à la première réponse rencontrée,
            # puis rend cette liste, où on ajoute la réponse.
            liste = reponses.setdefault(resultat["id"], [])
            liste.append((fichier.stem, resultat["passage"], resultat))
    return reponses


def ecrire_entete():
    # La consigne, puis toutes les fiches : le juge vérifie les faits dans la base.
    consigne = CONSIGNE_JUGE.read_text(encoding="utf-8").strip()
    fiches = [f.read_text(encoding="utf-8").strip() for f in sorted(DOSSIER_BASE.glob("*.md"))]
    base = "# Base de connaissances\n\n" + "\n\n---\n\n".join(fiches)
    return consigne + "\n\n---\n\n" + base


def ecrire_question(question, lettres_et_resultats):
    identifiant = question["id"]
    # enumerate(..., start=1) donne le numéro (1, 2, 3...) et l'élément : le juge répond
    # dans cet ordre, donc les numéros évitent toute confusion.
    points_cles = "\n".join(
        f"{numero}. {point}" for numero, point in enumerate(question["points_cles"], start=1)
    )
    fiches = "\n".join(
        f"{numero}. {fiche}"
        for numero, fiche in enumerate(question["fiches_attendues"], start=1)
    ) or "aucune"
    blocs = [
        f"# {identifiant}",
        f"## Demande\n\n{question['question'].strip()}",
        f"## Réponse de référence\n\n{question['reponse_reference'].strip()}",
        f"## Points clés\n\n{points_cles}",
        f"## Fiches attendues (la principale en premier)\n\n{fiches}",
    ]
    for lettre, resultat in lettres_et_resultats:
        sources = ", ".join(resultat["sources"]) or "aucune"
        # Les ~~~ isolent la réponse, qui contient ses propres titres.
        blocs.append(
            f"## Réponse {lettre}\n\nSources citées : {sources}\n\n"
            f"~~~text\n{resultat['reponse'].strip()}\n~~~"
        )
    return "\n\n".join(blocs)


def main():
    questions = lire_yaml(Path("eval/questions.yaml")) + lire_yaml(Path("eval/pieges.yaml"))
    reponses = lire_reponses()
    hasard = random.Random(GRAINE)

    melanges = {}  # {id de question: [(lettre, résultat), ...]}, pour écrire les lots
    correspondance = {}  # {id de question: {lettre: {modèle, passage}}}, pour retrouver l'auteur
    for question in questions:
        identifiant = question["id"]
        liste = list(reponses[identifiant])
        hasard.shuffle(liste)  # un ordre différent à chaque question
        melanges[identifiant] = []
        correspondance[identifiant] = {}
        for lettre, (modele, passage, resultat) in zip(string.ascii_uppercase, liste):
            melanges[identifiant].append((lettre, resultat))
            correspondance[identifiant][lettre] = {"modele": modele, "passage": passage}

    DOSSIER_NOTATION.mkdir(parents=True, exist_ok=True)
    entete = ecrire_entete()
    # range(0, 23, 4) donne 0, 4, 8, ... : la position de départ de chaque lot.
    departs = range(0, len(questions), QUESTIONS_PAR_LOT)
    for numero, depart in enumerate(departs, start=1):
        choix = questions[depart:depart + QUESTIONS_PAR_LOT]
        feuilles = "\n\n---\n\n".join(ecrire_question(q, melanges[q["id"]]) for q in choix)
        texte = entete + "\n\n---\n\n# Feuilles à juger\n\n" + feuilles
        nom = f"lot-{numero}.md"
        (DOSSIER_NOTATION / nom).write_text(texte + "\n", encoding="utf-8")
        taille = len(texte.encode("utf-8")) // 1024
        print(nom, ":", len(choix), "questions,", len(melanges[choix[0]["id"]]), "réponses chacune,", taille, "Ko")

    contenu = yaml.safe_dump(correspondance, allow_unicode=True, sort_keys=False)
    (DOSSIER_NOTATION / "correspondance.yaml").write_text(contenu, encoding="utf-8")


if __name__ == "__main__":
    main()
