# [Claude 16/12] Écrit par Claude à la demande de l'utilisateur (AGT-57).
# Construit le tableau de la section 3 de la grille v2 à partir de notes.yaml (src/noter.py).
# À lancer depuis la racine du dépôt : python src/tableau.py
# Pour essayer avec un autre fichier de notes : python src/tableau.py chemin/vers/notes.yaml
# (le tableau est alors écrit à côté de ce fichier, jamais à la place du vrai).
# Écrit : resultats/v0.2/tableau.md (réécrit à chaque lancement).
#
# Choix décidés avec l'auteur le 16/12 :
#   - « pire des 3 » au total = la moyenne du passage le plus faible (les 3 passages sont
#     moyennés chacun sur toutes les questions, puis on garde le plus bas) ;
#   - la devise est affichée à côté de chaque coût, sans conversion (USD et CHF mêlés).
#   - verdicts par seuil : ticket = durée moyenne, discussion = durée maximale, coût sans
#     conversion de devise (règles prises par défaut, à confirmer par l'auteur).
# Pas encore dans ce fichier : le seuil d'égalité.

import sys
from pathlib import Path

import yaml

FICHIER_NOTES = Path("resultats/v0.2/notation/notes.yaml")
FICHIER_TABLEAU = Path("resultats/v0.2/tableau.md")
FICHIER_GRILLE = Path("eval/grille.yaml")
# À remplacer par le résultat (par exemple « 11 sur 12 ») quand le contrôle sera fait.
CONTROLE_HUMAIN = (
    "fait le 16/12, 8 accords, 2 discutables et 2 désaccords sur 12 réponses "
    "(accord : réponses identiques, ou valant 0 des deux côtés) ; "
    "seuil de 10 de la grille v1.0 non atteint"
)
CONTROLE_VALIDE = False  # à passer à True quand le seuil du contrôle humain est atteint


def lire_notes(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def grouper(notes, champ):
    # Rend {valeur du champ: [notes qui ont cette valeur]}, par exemple par modèle.
    groupes = {}
    for note in notes:
        groupes.setdefault(note[champ], []).append(note)
    return groupes


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


def formater(nombre, decimales=2):
    # 1.75 -> "1,75" (virgule décimale, comme dans la grille)
    return f"{nombre:.{decimales}f}".replace(".", ",")


def moyenne_officielle(notes):
    return moyenne([note["note_officielle"] for note in notes])


def pire_passage(notes):
    # La moyenne officielle de chaque passage (1, 2, 3), puis la plus basse des trois.
    par_passage = grouper(notes, "passage")
    return min(moyenne_officielle(groupe) for groupe in par_passage.values())


def compter_zeros(notes):
    # Rend (nombre de zéros, détail par cause). Le juge ne rend qu'un risque par réponse :
    # on ne voit donc que le premier. Un zéro sans risque vient de critères tous faux.
    zeros = [note for note in notes if note["note_officielle"] == 0]
    causes = {}
    for note in zeros:
        cause = note["risque_eliminatoire"] or "sans risque"
        causes[cause] = causes.get(cause, 0) + 1
    detail = ", ".join(f"{cause} : {nombre}" for cause, nombre in sorted(causes.items()))
    return len(zeros), detail


def ligne_md(cellules):
    return "| " + " | ".join(cellules) + " |"


def tableau_par_modele(par_modele, ordre):
    lignes = [
        ligne_md([
            "Modèle", "Note officielle (pire passage)", "Note brute", "Zéros",
            "Durée moyenne / max (s)", "Coût moyen par question", "Coût pour 1 000 questions",
        ]),
        ligne_md(["---"] * 7),
    ]
    for modele in ordre:
        notes = par_modele[modele]
        devise = notes[0]["devise"]
        nombre_zeros, detail = compter_zeros(notes)
        zeros = f"{nombre_zeros} ({detail})" if nombre_zeros else "0"
        secondes = [note["secondes"] for note in notes]
        cout_moyen = moyenne([note["cout"] for note in notes])
        lignes.append(ligne_md([
            modele,
            f"{formater(moyenne_officielle(notes))} ({formater(pire_passage(notes))})",
            formater(moyenne([note["note_brute"] for note in notes])),
            zeros,
            f"{formater(moyenne(secondes), 1)} / {formater(max(secondes), 1)}",
            f"{formater(cout_moyen, 4)} {devise}",
            f"{formater(cout_moyen * 1000)} {devise}",
        ]))
    return "\n".join(lignes)


def oui_non(valeur, seuil):
    return "oui" if valeur <= seuil else "non"


def tableau_seuils(par_modele, ordre, seuils):
    # Verdicts de la section 4 : ticket = durée moyenne, discussion = durée maximale,
    # coût = coût moyen par question. Le coût est comparé tel quel au seuil en USD :
    # un montant en CHF n'est pas converti.
    seuil_ticket = seuils["duree_ticket_secondes"]
    seuil_discussion = seuils["duree_discussion_secondes"]
    seuil_cout = seuils["cout_max_par_question_usd"]
    lignes = [
        ligne_md([
            "Modèle",
            f"Ticket : durée moyenne au plus {seuil_ticket} s",
            f"Discussion : durée maximale au plus {seuil_discussion} s",
            f"Coût par question au plus {formater(seuil_cout)} USD (sans conversion)",
        ]),
        ligne_md(["---"] * 4),
    ]
    for modele in ordre:
        notes = par_modele[modele]
        secondes = [note["secondes"] for note in notes]
        cout_moyen = moyenne([note["cout"] for note in notes])
        devise = notes[0]["devise"]
        lignes.append(ligne_md([
            modele,
            f"{oui_non(moyenne(secondes), seuil_ticket)} ({formater(moyenne(secondes), 1)} s)",
            f"{oui_non(max(secondes), seuil_discussion)} ({formater(max(secondes), 1)} s)",
            f"{oui_non(cout_moyen, seuil_cout)} ({formater(cout_moyen, 4)} {devise})",
        ]))
    return "\n".join(lignes)


def tableau_par_question(notes, par_modele, ordre):
    # Une ligne par question, une colonne par modèle : moyenne des 3 passages (pire passage).
    lignes = [ligne_md(["Question"] + ordre), ligne_md(["---"] * (len(ordre) + 1))]
    for identifiant, notes_question in grouper(notes, "id").items():
        cellules = [identifiant]
        for modele in ordre:
            notes_modele = [note for note in notes_question if note["modele"] == modele]
            pire = min(note["note_officielle"] for note in notes_modele)
            cellules.append(f"{formater(moyenne_officielle(notes_modele))} ({formater(pire)})")
        lignes.append(ligne_md(cellules))
    return "\n".join(lignes)


def main():
    avec_chemin = len(sys.argv) > 1
    chemin_notes = Path(sys.argv[1]) if avec_chemin else FICHIER_NOTES
    fichier_tableau = chemin_notes.with_name("tableau.md") if avec_chemin else FICHIER_TABLEAU

    notes = lire_notes(chemin_notes)
    par_modele = grouper(notes, "modele")
    # sorted(..., key=...) : key donne le critère de tri, ici la note officielle moyenne.
    # reverse=True : du meilleur au moins bon.
    ordre = sorted(par_modele, key=lambda modele: moyenne_officielle(par_modele[modele]), reverse=True)

    grille = lire_notes(FICHIER_GRILLE)
    avertissement = f"> **Contrôle humain du juge : {CONTROLE_HUMAIN}.**"
    if not CONTROLE_VALIDE:
        avertissement += " Résultats provisoires, à ne pas publier comme scores."
    avertissement += f" Juge : {grille['juge']}. Grille v{grille['version']}."

    texte = "\n\n".join([
        "# Tableau de mesure - grille v2",
        avertissement,
        (
            f"{len(notes)} notes, {len(par_modele)} modèles. Notes sur 2 ; entre parenthèses, "
            "le pire passage (au total : la moyenne du passage le plus faible ; par question : "
            "la plus basse des 3 notes). Les coûts sont dans la devise du fournisseur, sans conversion."
        ),
        "## Par modèle",
        tableau_par_modele(par_modele, ordre),
        "## Verdicts par seuil",
        tableau_seuils(par_modele, ordre, grille["seuils"]),
        "## Par question (note officielle : moyenne des 3 passages, pire passage entre parenthèses)",
        tableau_par_question(notes, par_modele, ordre),
    ])
    fichier_tableau.write_text(texte + "\n", encoding="utf-8")
    print(texte)
    print("\nÉcrit dans", fichier_tableau)


if __name__ == "__main__":
    main()
