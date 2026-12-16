# Runbook : relancer une mesure du banc

Le banc pose les mêmes questions à chaque modèle, 3 fois chacune. Un juge (un modèle, dans l'application Claude) répond ensuite oui ou non à chaque critère de la [grille de notation](mesure/grille-notation-v2.md), sans connaître le modèle. Le code calcule la note, puis un humain contrôle 12 réponses. Ce runbook décrit la chaîne complète, de la première question au tableau.

> **Attention :** chaque lancement du banc est payant et **remplace** les fichiers du dossier de la version (`resultats/v0.2/` aujourd'hui). Lire « Avant de lancer ».

## Prérequis

- Installation faite en suivant le [README](../README.md#installation-sur-un-nouveau-poste-windows).
- PowerShell ouvert à la **racine du dépôt**, environnement virtuel activé (`(.venv)` au début de l'invite).
- Fichier `.env` rempli :
  - `ANTHROPIC_API_KEY` pour Haiku ;
  - `INFOMANIAK_API_TOKEN` et `INFOMANIAK_PRODUCT_ID` pour Mistral, Apertus et Qwen.
- Un accès à l'application Claude pour le juge (Claude Opus 5.5, effort Extra).

## Avant de lancer

1. **Changer de version.** Le dossier `resultats/v0.2` est écrit en dur à 6 endroits : `src/banc.py`, `src/preparer_notation.py`, `src/noter.py`, `src/controle.py` (ligne `DOSSIER_NOTATION`) et `src/tableau.py` (deux lignes, `FICHIER_NOTES` et `FICHIER_TABLEAU`). Pour une nouvelle version, les remplacer tous, sinon la mesure écrase la précédente. (À améliorer : un seul endroit.)
2. Vérifier que les résultats actuels sont commités :

   ```powershell
   git status
   ```

   Aucun fichier de `resultats/` ne doit apparaître.
3. Vérifier la liste des modèles : ligne `banc` de [`config.toml`](../config.toml). **Ne plus la changer** une fois les lots préparés (étape 3) : les lettres anonymes changeraient et ne correspondraient plus aux jugements déjà faits.

## La chaîne, dans l'ordre

| Étape | Qui | Commande | Fichiers écrits dans `resultats/<version>/` |
|---|---|---|---|
| 1. Essai (facultatif) | script | `python src/banc.py essai` | `Haiku-essai.yaml` |
| 2. Banc | script | `python src/banc.py` | `<Modèle>.yaml`, un par modèle |
| 3. Lots anonymes | script | `python src/preparer_notation.py` | `notation/lot-1.md` à `lot-6.md`, `notation/correspondance.yaml` |
| 4. Juge | humain | (application Claude) | `notation/juge-lot-1.json` à `juge-lot-6.json` |
| 5. Contrôle humain | script et humain | `python src/controle.py preparer`, puis remplir, puis `python src/controle.py comparer` | `notation/controle-feuille.md`, `notation/controle-humain.yaml` |
| 6. Notes | script | `python src/noter.py` | `notation/notes.yaml` |
| 7. Tableau | script | `python src/tableau.py` | `tableau.md` |
| 8. Clôture | humain | voir plus bas | |

### 1. Essai

Haiku seul, 1 passage, les 2 derniers pièges. Il vérifie les clés et les chemins avant de payer le banc complet. Son fichier est ignoré ensuite.

### 2. Banc

Chaque modèle de la liste `banc` répond 3 fois aux questions de [`eval/questions.yaml`](../eval/questions.yaml) (20) et de [`eval/pieges.yaml`](../eval/pieges.yaml) (3), soit 69 réponses par modèle. Trois passages, parce qu'un modèle ne répond pas toujours pareil : on regarde la moyenne et le pire des trois. Chaque réponse est enregistrée avec ses sources, le temps, les jetons et le coût.

`python src/banc.py langchain` lance la version LangChain de Haiku (mesure de la v0.1, non utilisée en v0.2). Le mot s'écrit en minuscules : écrit autrement, il est ignoré et c'est le mode normal qui part.

Repères de la v0.2 (calculés d'après les moyennes du tableau, non chronométrés) :

| Modèle | Coût des 69 réponses | Durée moyenne par réponse |
|---|---|---|
| Haiku | 0,17 USD | 8,1 s |
| Mistral | 0,17 CHF | 4,1 s |
| Apertus | 0,67 CHF | 11,1 s |
| Qwen | 1,04 CHF | 27,8 s |

Les quatre modèles ensemble : environ 2 CHF et 0,17 USD, et environ 1 heure.

### 3. Lots anonymes

Mélange toutes les réponses (graine fixe : le mélange est le même à chaque lancement), remplace le modèle et le passage par une lettre (A à L, par question) et découpe en lots de 4 questions. Chaque lot commence par la consigne du juge ([`eval/consigne-juge.md`](../eval/consigne-juge.md)) et la base de connaissances `kb/`, pour que le juge puisse vérifier qu'une information n'est pas inventée. `correspondance.yaml` garde la clé lettre vers modèle : ne la montrer à personne avant la fin.

### 4. Juge

Pour chaque lot : une nouvelle conversation, Claude Opus 5.5 en effort Extra, le fichier `lot-n.md` joint. Copier le tableau JSON de la réponse, et lui seul, dans `notation/juge-lot-n.json`. Le juge ne donne jamais de note : un oui ou non par critère et un code de risque.

### 5. Contrôle humain

À faire **avant** d'ouvrir `juge-lot-*.json` et `notes.yaml`.

1. `python src/controle.py preparer` écrit la feuille (règles, corrigé, 12 réponses de T05, T13 et PI02 pour les 4 modèles, avec les fiches de la base attendues et citées) et le fichier à remplir. Il refuse de tourner si `controle-humain.yaml` existe déjà. `python src/controle.py feuille` réécrit seulement la feuille, sans toucher à la saisie.
2. Remplir `controle-humain.yaml` à partir de la seule feuille : `true` ou `false` pour chaque critère, dans l'ordre des numéros ; `fiches_attendues_citees` entre crochets (`[true]`, ou `[]` si aucune fiche n'est attendue) ; `risque_eliminatoire` : `null` ou un code (R1, R2...).
3. `python src/controle.py comparer` compare la saisie au juge et affiche les écarts avec la justification du juge.

Lecture du résultat : accord (réponses identiques, ou valant 0 des deux côtés), discutable, désaccord. R1 (information inventée) ne se vérifie pas sans relire les fiches : un écart sur R1 est classé discutable, ou tranché par un tiers qui connaît le domaine. Le seuil de la grille v1.0 (10 identiques sur 12) n'a pas été atteint à la v0.2 ; la règle de comparaison est à revoir pour la grille v1.1.

### 6. Notes

Lit les 6 fichiers du juge, vérifie qu'ils sont complets et cohérents (JSON valide, aucune réponse manquante, en double ou inconnue), retrouve le modèle derrière chaque lettre, mesure la longueur de la réponse, puis calcule la note sur 2 avec `calculer_note` (`src/notation.py`) : une note officielle (0 si un risque éliminatoire est relevé) et une note brute (sans l'éliminatoire, pour le diagnostic). En cas d'erreur, le message nomme le fichier fautif.

### 7. Tableau

Moyenne et pire passage par modèle, verdicts par seuil (durée, coût ; seuils dans [`eval/grille.yaml`](../eval/grille.yaml)) et tableau par question. Avant de le lancer, mettre à jour dans `src/tableau.py` les constantes `CONTROLE_HUMAIN` (le résultat du contrôle) et `CONTROLE_VALIDE`. Tant que `CONTROLE_VALIDE` vaut `False`, le tableau indique « résultats provisoires ».

### 8. Clôture

Mettre à jour la page de mesure et le [registre des risques](risk-register.md) (R7). Puis `git status` (ni `.env` ni `CLAUDE.local.md`) et ajouter les fichiers un par un, sans le fichier d'essai ni la feuille de contrôle (qu'on peut régénérer).

## Les fichiers de la chaîne

| Fichier | Rôle |
|---|---|
| `src/banc.py` | pose les questions aux modèles (modes `essai` et `langchain`) |
| `src/preparer_notation.py` | mélange, anonymise et découpe en lots |
| `src/notation.py` | contient `calculer_note` ; importé par `noter.py`, jamais lancé seul (son test se lance avec `python src/notation.py`) |
| `src/noter.py` | lit les jugements, vérifie, calcule les notes |
| `src/tableau.py` | construit le tableau de résultats |
| `src/controle.py` | contrôle humain (`preparer`, `feuille`, `comparer`) |
| `eval/questions.yaml`, `eval/pieges.yaml` | questions, points clés, fiches attendues |
| `eval/grille.yaml` | coefficients, seuils, risques éliminatoires |
| `eval/consigne-juge.md` | consigne du juge, versionnée |

## Erreurs connues

| Symptôme | Cause probable | Que faire |
|---|---|---|
| `FileNotFoundError` sur `config.toml` | commande lancée hors de la racine | revenir à la racine du dépôt |
| `ModuleNotFoundError` | environnement virtuel non activé, ou dépendances non installées | activer le venv, puis `pip install -r requirements.txt` |
| `KeyError` avec un nom de variable | variable absente de `.env` | compléter `.env` |
| Erreur 404 ou 422 chez Infomaniak | adresse de l'ancienne API (version 1) ou nom de modèle incomplet | vérifier `base_url` et `model` dans `config.toml` |
| `noter.py` : JSON invalide, réponse manquante | `juge-lot-n.json` vide, mal collé ou incomplet | le message nomme le fichier ; le refaire |
| `controle.py comparer` : reste des `null` | saisie incomplète, ou `[KB-05]` au lieu de `[true]` | corriger `controle-humain.yaml` |
| `UnicodeEncodeError` en redirigeant la sortie vers un fichier | encodage de la console Windows | lancer d'abord `$env:PYTHONIOENCODING = "utf-8"` |
| Arrêt du banc en cours de route | erreur du fournisseur : le script ne la gère pas | voir ci-dessous |

Après un arrêt, le fichier du modèle en cours est **incomplet**, et une relance repart de la première question du premier modèle. Pour ne pas repayer les modèles terminés, les retirer de la liste `banc` avant de relancer, puis remettre la liste (et ne pas préparer les lots avant que tous les modèles soient complets).

## Ce qui n'est pas encore fait

- Seuil d'égalité (le juge note deux fois les mêmes réponses) : non mesuré.
- Un seul code de risque par réponse : une liste est prévue pour la mesure suivante.
- La version du dossier est écrite à 6 endroits.
- La grille v1.1 (lisibilité, risques cumulés, règle de comparaison du contrôle humain) est à écrire.
