# [Claude 27/11] Écrit par Claude à la demande de l'utilisateur (AGT-23).
# Prépare la notation à l'aveugle : les réponses de resultats/ sont mélangées et
# les noms des modèles remplacés par des lettres.
# À lancer depuis la racine du dépôt : python src/preparer_notation.py
# Attention : relancer écrase les fichiers de resultats/notation/, notes comprises.

import random
from pathlib import Path

import yaml

DOSSIER_RESULTATS = Path("resultats")
DOSSIER_NOTATION = DOSSIER_RESULTATS / "notation"
# Une "graine" fixe : le mélange est le même à chaque lancement.
GRAINE = 2026
# Questions notées aussi par un humain, pour contrôler le juge.
QUESTIONS_DE_CONTROLE = ["T09", "T11", "T19"]


def lire_yaml(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def lire_reponses():
    # Rend {nom de section: {id de question: résultat}}, un fichier par modèle.
    reponses = {}
    for fichier in sorted(DOSSIER_RESULTATS.glob("*.yaml")):
        reponses[fichier.stem] = {r["id"]: r for r in lire_yaml(fichier)}
    return reponses


def ecrire_question(question, lettres, reponses, avec_note):
    identifiant = question["id"]
    attendues = ", ".join(question["fiches_attendues"]) or "aucune"
    blocs = [
        f"# {identifiant}",
        f"## Demande\n\n{question['question'].strip()}",
        f"## Réponse de référence\n\n{question['reponse_reference'].strip()}",
        "## Points clés\n\n" + "\n".join(f"- {p}" for p in question["points_cles"]),
        f"## Fiches attendues (la principale en premier)\n\n{attendues}",
    ]
    for lettre, section in lettres.items():
        resultat = reponses[section][identifiant]
        sources = ", ".join(resultat["sources"]) or "aucune"
        # Les ~~~ isolent la réponse, qui contient ses propres titres.
        blocs.append(
            f"## Réponse {lettre}\n\nSources citées : {sources}\n\n"
            f"~~~text\n{resultat['reponse'].strip()}\n~~~"
        )
        if avec_note:
            blocs.append(f"**Ma note pour {identifiant} {lettre} (0, 1 ou 2) :** ")
    return "\n\n".join(blocs)


def main():
    questions = lire_yaml(Path("eval/questions.yaml"))
    reponses = lire_reponses()
    hasard = random.Random(GRAINE)

    correspondance = {}
    for question in questions:
        sections = list(reponses)
        hasard.shuffle(sections)  # un ordre différent à chaque question
        correspondance[question["id"]] = dict(zip("ABCDEF", sections))

    lots = {
        "lot-1.md": (questions[:10], False),
        "lot-2.md": (questions[10:], False),
        "controle.md": ([q for q in questions if q["id"] in QUESTIONS_DE_CONTROLE], True),
    }

    DOSSIER_NOTATION.mkdir(exist_ok=True)
    for nom, (choix, avec_note) in lots.items():
        texte = "\n\n---\n\n".join(
            ecrire_question(q, correspondance[q["id"]], reponses, avec_note) for q in choix
        )
        (DOSSIER_NOTATION / nom).write_text(texte + "\n", encoding="utf-8")
        print(nom, ":", len(choix), "questions,", len(reponses), "réponses chacune")

    contenu = yaml.safe_dump(correspondance, allow_unicode=True, sort_keys=False)
    (DOSSIER_NOTATION / "correspondance.yaml").write_text(contenu, encoding="utf-8")


if __name__ == "__main__":
    main()
