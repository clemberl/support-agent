# Runbook : relancer le banc de mesure

Le banc envoie les 20 questions de [`eval/questions.yaml`](../eval/questions.yaml) aux modèles, et enregistre les réponses, les sources, le temps, les jetons et le coût. Il ne note pas les réponses : la notation est une étape à part, non décrite ici.

> **Attention :** chaque lancement est payant et **remplace** les fichiers de résultats existants dès la première réponse. Lire « Avant de lancer ».

## Prérequis

- Installation faite en suivant le [README](../README.md#installation-sur-un-nouveau-poste-windows).
- PowerShell ouvert à la **racine du dépôt**, environnement virtuel activé (`(.venv)` au début de l'invite).
- Fichier `.env` rempli :
  - `ANTHROPIC_API_KEY` pour Haiku ;
  - `INFOMANIAK_API_TOKEN` et `INFOMANIAK_PRODUCT_ID` pour Mistral, Apertus et Qwen.

## Avant de lancer

1. Vérifier que les résultats actuels sont bien commités, sinon ils seront perdus :

   ```powershell
   git status
   ```

   Aucun fichier de `resultats/` ne doit apparaître.

2. Vérifier la liste des modèles : ligne `banc` de [`config.toml`](../config.toml). Pour n'en mesurer qu'un, réduire la liste, puis la remettre ensuite.

## Commandes

| Mode | Commande | Modèles | Fichiers écrits |
|---|---|---|---|
| Cœur écrit à la main | `python src/banc.py` | ceux de la liste `banc` | `resultats/<Modèle>.yaml` |
| Version LangChain | `python src/banc.py langchain` | Haiku seul | `resultats/Haiku-LangChain.yaml` |

Le mot `langchain` s'écrit en minuscules. Écrit autrement, il est ignoré : c'est le mode cœur qui part, sur tous les modèles de la liste.

## Résultat attendu

- Dans le terminal, une ligne par question : modèle, identifiant de la question (T01...), secondes, jetons d'entrée, jetons de sortie, coût.
- Un fichier par modèle dans `resultats/`, réécrit après chaque question, avec 20 réponses à la fin.

Repères de la mesure des 27 et 28/11/2026 :

| Modèle | Coût des 20 questions | Temps moyen par question |
|---|---|---|
| Haiku | 0,05 USD | 8,5 s |
| Mistral | 0,05 CHF | 6,9 s |
| Apertus | 0,20 CHF | 14,8 s |
| Qwen | 0,39 CHF | 29,8 s |
| Haiku avec LangChain | 0,05 USD | 9,1 s |

Les quatre modèles du mode cœur prennent environ 20 minutes au total.

## Après le lancement

- [`resultats/tableau.md`](../resultats/tableau.md) n'est **pas** mis à jour par le script.
- Les notes de `resultats/notation/` et `resultats/notation-langchain/` portent sur les anciennes réponses : elles ne valent pas pour les nouvelles.
- Pour abandonner les nouvelles réponses et revenir à la dernière version commitée d'un fichier (les nouvelles sont alors effacées) :

  ```powershell
  git restore resultats/Haiku.yaml
  ```

## Erreurs connues

| Symptôme | Cause probable | Que faire |
|---|---|---|
| `FileNotFoundError` sur `config.toml` | commande lancée hors de la racine | revenir à la racine du dépôt |
| `ModuleNotFoundError` | environnement virtuel non activé, ou dépendances non installées | activer le venv, puis `pip install -r requirements.txt` |
| `KeyError` avec un nom de variable | variable absente de `.env` | compléter `.env` |
| Erreur 404 ou 422 chez Infomaniak | adresse de l'ancienne API (version 1) ou nom de modèle incomplet | vérifier `base_url` et `model` dans `config.toml` |
| Arrêt en cours de route | erreur du fournisseur : le script ne la gère pas | voir ci-dessous |

Après un arrêt, le fichier du modèle en cours est **incomplet**, et une relance repart de la première question du premier modèle. Pour ne pas repayer les modèles terminés, les retirer de la liste `banc` avant de relancer, puis remettre la liste.
