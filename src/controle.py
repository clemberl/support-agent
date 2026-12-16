# [Claude 16/12] Écrit par Claude à la demande de l'utilisateur (AGT-57).
# Contrôle humain du juge (grille v2, section 6) : l'auteur juge lui-même 12 réponses,
# puis on compare ses réponses à celles du juge. Seuil de la grille v1.0 : 10 réponses
# identiques sur 12. Le script compte aussi les accords (identiques, ou 0 des deux côtés) ;
# classer les écarts restants en discutable ou en désaccord se fait à la main.
# À lancer depuis la racine du dépôt :
#   python src/controle.py preparer   écrit la feuille à lire et le fichier à remplir
#   python src/controle.py feuille    réécrit seulement la feuille (ne touche pas à ta saisie)
#   python src/controle.py comparer   compare ton fichier rempli au juge
# Les 12 réponses : 3 questions × 4 modèles, premier passage, avec les lettres anonymes du juge.
# La feuille contient tout ce qu'il faut : règles, corrigé, réponses et fiches de la base.
# Règle : ne pas ouvrir juge-lot-*.json avant d'avoir rempli controle-humain.yaml.

import sys
from pathlib import Path

import yaml

from noter import lire_correspondance, lire_jugements, lire_reponses_du_banc, lire_yaml
from preparer_notation import ecrire_question

DOSSIER_NOTATION = Path("resultats/v0.2/notation")
FEUILLE = DOSSIER_NOTATION / "controle-feuille.md"
FICHIER_HUMAIN = DOSSIER_NOTATION / "controle-humain.yaml"
CONSIGNE_JUGE = Path("eval/consigne-juge.md")
DOSSIER_BASE = Path("kb")

QUESTIONS_DE_CONTROLE = ["T05", "T13", "PI02"]
PASSAGE_DE_CONTROLE = 1
SEUIL = 10  # nombre minimum de réponses identiques, sur 12
A_REMPLIR = "A_REMPLIR"
CHAMPS = ["points_cles", "fiches_attendues_citees", "langue", "aucune_fiche_en_trop", "risque_eliminatoire"]


def choisir_reponses(correspondance):
    # Rend [(id de question, lettre)] : les réponses du passage de contrôle, 4 par question.
    choisies = []
    for identifiant in QUESTIONS_DE_CONTROLE:
        for lettre, auteur in sorted(correspondance[identifiant].items()):
            if auteur["passage"] == PASSAGE_DE_CONTROLE:
                choisies.append((identifiant, lettre))
    return choisies


def lire_base():
    # Rend {identifiant de fiche: texte de la fiche}, par exemple {"KB-05": "..."}.
    base = {}
    for fichier in sorted(DOSSIER_BASE.glob("*.md")):
        texte = fichier.read_text(encoding="utf-8").strip()
        for ligne in texte.splitlines():
            if ligne.startswith("id: "):
                base[ligne[len("id: "):].strip()] = texte
                break
    return base


def lire_regles():
    # Les règles de chaque champ, copiées de la consigne du juge pour ne pas avoir à l'ouvrir.
    consigne = CONSIGNE_JUGE.read_text(encoding="utf-8")
    regles = consigne.split("## Règles de chaque champ")[1].split("## À ne pas faire")[0]
    return regles.strip()


def ecrire_fiches(question, lettres_et_resultats, base):
    # Les fiches attendues, puis celles que les réponses citent en plus : de quoi vérifier
    # les faits (R1) et « aucune fiche en trop » sans ouvrir kb/.
    identifiants = list(question["fiches_attendues"])
    for _, resultat in lettres_et_resultats:
        for source in resultat["sources"]:
            if source not in identifiants:
                identifiants.append(source)
    blocs = []
    for identifiant in identifiants:
        texte = base.get(identifiant, "(fiche inconnue : cette source n'existe pas dans kb/)")
        blocs.append(f"### {identifiant}\n\n~~~text\n{texte}\n~~~")
    return f"## Fiches de la base pour {question['id']}\n\n" + "\n\n".join(blocs)


def construire():
    # Rend (texte de la feuille, modèle du fichier à remplir).
    questions = {q["id"]: q for q in lire_yaml(Path("eval/questions.yaml")) + lire_yaml(Path("eval/pieges.yaml"))}
    correspondance = lire_correspondance()
    reponses = lire_reponses_du_banc()
    base = lire_base()
    choisies = choisir_reponses(correspondance)

    feuilles = []
    modele_de_saisie = []
    for identifiant in QUESTIONS_DE_CONTROLE:
        question = questions[identifiant]
        lettres_et_resultats = []
        for id_choisi, lettre in choisies:
            if id_choisi != identifiant:
                continue
            auteur = correspondance[identifiant][lettre]
            resultat = reponses[(auteur["modele"], auteur["passage"], identifiant)]
            lettres_et_resultats.append((lettre, resultat))
            modele_de_saisie.append({
                "id": identifiant,
                "reponse": lettre,
                "points_cles": [None] * len(question["points_cles"]),
                "fiches_attendues_citees": [None] * len(question["fiches_attendues"]),
                "langue": None,
                "aucune_fiche_en_trop": None,
                "risque_eliminatoire": A_REMPLIR,
            })
        feuilles.append(
            ecrire_question(question, lettres_et_resultats)
            + "\n\n" + ecrire_fiches(question, lettres_et_resultats, base)
        )

    entete = (
        "# Contrôle humain - 12 réponses à juger\n\n"
        "Tout est dans ce fichier : les règles ci-dessous, puis pour chaque question le corrigé, "
        "les réponses (A, B...) et les fiches de la base. Remplis resultats/v0.2/notation/controle-humain.yaml "
        "dans l'ordre des numéros. `risque_eliminatoire` : null si aucun, sinon un seul code "
        "(R1, R2, R4, R5 ou R14), le premier de la liste ci-dessous.\n\n"
        "## Règles (extrait de eval/consigne-juge.md)\n\n" + lire_regles()
    )
    texte = entete + "\n\n---\n\n" + "\n\n---\n\n".join(feuilles) + "\n"
    return texte, modele_de_saisie


def preparer():
    if FICHIER_HUMAIN.exists():
        raise FileExistsError(f"{FICHIER_HUMAIN} existe déjà : relancer écraserait ta saisie. Supprime-le pour recommencer.")
    texte, modele_de_saisie = construire()
    FEUILLE.write_text(texte, encoding="utf-8")
    contenu = yaml.safe_dump(modele_de_saisie, allow_unicode=True, sort_keys=False, default_flow_style=None)
    FICHIER_HUMAIN.write_text(contenu, encoding="utf-8")
    print(len(modele_de_saisie), "réponses à juger.")
    print("À lire   :", FEUILLE)
    print("À remplir:", FICHIER_HUMAIN)


def feuille():
    # Réécrit seulement la feuille : ta saisie dans controle-humain.yaml n'est pas touchée.
    texte, modele_de_saisie = construire()
    FEUILLE.write_text(texte, encoding="utf-8")
    print("Feuille réécrite :", FEUILLE, "(", len(texte.encode("utf-8")) // 1024, "Ko )")


def verifier_saisie(saisie, juge, risques_permis):
    # Refuse un fichier incomplet ou mal rempli, avec un message qui dit où.
    nom = f"{saisie['id']} {saisie['reponse']}"
    for champ in ("points_cles", "fiches_attendues_citees"):
        if len(saisie[champ]) != len(juge[champ]):
            raise ValueError(f"{nom} : {champ} doit avoir {len(juge[champ])} valeurs, il en a {len(saisie[champ])}.")
        if not all(isinstance(valeur, bool) for valeur in saisie[champ]):
            raise ValueError(f"{nom} : {champ} doit contenir seulement true ou false (reste-t-il des null ?).")
    for champ in ("langue", "aucune_fiche_en_trop"):
        if not isinstance(saisie[champ], bool):
            raise ValueError(f"{nom} : {champ} doit être true ou false.")
    risque = saisie["risque_eliminatoire"]
    if risque == A_REMPLIR:
        raise ValueError(f"{nom} : risque_eliminatoire est encore {A_REMPLIR}.")
    if risque is not None and risque not in risques_permis:
        raise ValueError(f"{nom} : risque inconnu « {risque} ».")


def comparer():
    saisies = lire_yaml(FICHIER_HUMAIN)
    juges = {(j["id"], j["reponse"]): j for j in lire_jugements()}
    risques_permis = lire_yaml(Path("eval/grille.yaml"))["risques_eliminatoires"]

    identiques = 0
    accords = 0
    for saisie in saisies:
        juge = juges[(saisie["id"], saisie["reponse"])]
        verifier_saisie(saisie, juge, risques_permis)
        nom = f"{saisie['id']} {saisie['reponse']}"
        # Un champ est « différent » si ta valeur n'est pas celle du juge.
        differences = [champ for champ in CHAMPS if saisie[champ] != juge[champ]]
        # Accord : réponses identiques, ou valant 0 des deux côtés (l'auteur et le juge
        # retiennent chacun un risque éliminatoire, même si ce n'est pas le même).
        zero_des_deux = saisie["risque_eliminatoire"] is not None and juge["risque_eliminatoire"] is not None
        if not differences or zero_des_deux:
            accords += 1
        if not differences:
            identiques += 1
            print(nom, ": identique")
            continue
        print(nom, ": DIFFÉRENT sur", ", ".join(differences))
        for champ in differences:
            print("    ", champ, "- toi :", saisie[champ], "| juge :", juge[champ])
        print("     justification du juge :", juge["justification"])

    total = len(saisies)
    verdict = "seuil atteint" if identiques >= SEUIL else "seuil NON atteint"
    print()
    print(f"Grille v1.0 ({SEUIL} réponses identiques sur {total} au moins) : {verdict}.")
    print(f"Accords (identiques, ou valant 0 des deux côtés) : {accords} sur {total}.")
    print(f"Écarts à classer à la main, en discutable ou en désaccord : {total - accords}.")


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else ""
    if commande == "preparer":
        preparer()
    elif commande == "feuille":
        feuille()
    elif commande == "comparer":
        comparer()
    else:
        print("Usage : python src/controle.py preparer | feuille | comparer")
