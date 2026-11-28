# [Claude 28/11] Écrit par Claude à la demande de l'utilisateur (AGT-24).
# Variante de preparer_notation.py : prépare la notation à l'aveugle de deux séries
# seulement (cœur écrit à la main et LangChain, même modèle).
# Elle écrit dans resultats/notation-langchain/ et ne touche pas à resultats/notation/.
# À lancer depuis la racine du dépôt : python src/preparer_notation_langchain.py
# Attention : relancer écrase les feuilles de ce dossier.

import random
from pathlib import Path

import yaml

from preparer_notation import GRAINE, ecrire_question, lire_yaml

SERIES = ["Haiku", "Haiku-LangChain"]
DOSSIER_NOTATION = Path("resultats/notation-langchain")

def main():
    questions = lire_yaml(Path("eval/questions.yaml"))
    reponses = {}
    for serie in SERIES:
        resultats = lire_yaml(Path(f"resultats/{serie}.yaml"))
        reponses[serie] = {r["id"]: r for r in resultats}
        if len(reponses[serie]) != len(questions):
            raise SystemExit(f"{serie} : {len(reponses[serie])} réponses sur {len(questions)}")

    hasard = random.Random(GRAINE)
    correspondance = {}
    for question in questions:
        series = list(SERIES)
        hasard.shuffle(series)  # un ordre différent à chaque question
        correspondance[question["id"]] = dict(zip("AB", series))

    DOSSIER_NOTATION.mkdir(exist_ok=True)
    for nom, choix in {"lot-1.md": questions[:10], "lot-2.md": questions[10:]}.items():
        texte = "\n\n---\n\n".join(
            ecrire_question(q, correspondance[q["id"]], reponses, False) for q in choix
        )
        (DOSSIER_NOTATION / nom).write_text(texte + "\n", encoding="utf-8")
        print(nom, ":", len(choix), "questions,", len(SERIES), "réponses chacune")

    contenu = yaml.safe_dump(correspondance, allow_unicode=True, sort_keys=False)
    (DOSSIER_NOTATION / "correspondance.yaml").write_text(contenu, encoding="utf-8")


if __name__ == "__main__":
    main()
