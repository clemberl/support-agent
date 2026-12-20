# support-agent

Agent de support IA pour une caisse de compensation : il répond aux questions des assurés à partir d'une base de connaissances et cite ses sources. Remplacez les fiches par les vôtres et choisissez le modèle dans un fichier de configuration. Le contenu de ce dépôt (fiches, questions) est rédigé pour la démonstration. Les fiches citent en tête leur source publique ou signalent qu'elles sont fictives. Aucune donnée réelle de client.

## Ce que fait la v0.2

- **Répondre avec ses sources :** la route `POST /ask`, protégée par une clé d'accès, répond à partir des fiches et rend leurs identifiants.
- **Appeler des outils :** l'agent cherche dans les fiches, crée la demande dans Jira Service Management (JSM), ajoute une note interne et répond à l'usager.
- **Demander confirmation :** un collaborateur valide ou refuse chaque écriture dans JSM. Sans confirmation, rien n'est écrit.
- **Passer la main :** en cas de réclamation, de question hors périmètre, de demande incomplète ou de doute, l'agent prépare une note interne pour le collaborateur et un message qui prévient l'usager.
- **Limiter les risques :** la question est traitée comme une donnée, pas comme une consigne. Les formats courants de numéros AVS, d'IBAN, de cartes bancaires et de comptes postaux suisses sont masqués avant l'envoi au modèle et dans la réponse.

**Limites :**

- L'agent avec outils se lance dans le terminal (voir plus bas) ; `POST /ask` n'utilise pas les outils et n'écrit pas dans JSM.
- Les règles contre les injections sont détaillées sur `POST /ask`, mais tiennent en une phrase pour l'agent avec outils.
- Les noms et les autres données personnelles ne sont pas masqués.

Détail des risques : [registre des risques](docs/risk-register.md).

## Mesure

**Le score de qualité viendra quand la notation v2 sera stable.** Les durées et les coûts ci-dessous ne disent rien de la justesse des réponses.

| Modèle | Hébergement | Durée moyenne par réponse | Coût moyen par question |
|---|---|---|---|
| Claude Haiku 5.5 | hors de Suisse | 8,1 s | 0,0025 USD |
| Qwen3.8 27B (bêta) | Suisse (Infomaniak) | 27,8 s | 0,0151 CHF |
| Mistral Small 4 | Suisse (Infomaniak) | 4,1 s | 0,0025 CHF |
| Apertus v1.5 70B (bêta) | Suisse (Infomaniak) | 11,1 s | 0,0097 CHF |

Méthode : 20 questions et 3 questions pièges, 3 passages chacune, soit 69 réponses par modèle, par la fonction que `POST /ask` appelle. L'agent avec outils n'est pas mesuré. Les coûts suivent les prix notés dans `config.toml`, sans conversion entre devises. Détail, avec des notes provisoires à ne pas reprendre comme scores : [tableau.md](resultats/v0.2/tableau.md).

© 2026 Clément Bernard. Tous droits réservés. Pour l'utiliser dans votre caisse : https://www.linkedin.com/in/clembernard22/.

## Données et modèles

- **Lieu des données :** le modèle par défaut de la démonstration, Claude Haiku 5.5, est hébergé hors de Suisse. Aucune donnée réelle avec ce modèle.
- **Version des modèles :** dans `config.toml`, toujours une version précise, jamais « latest ».
- **Fiches :** base vérifiée le 18/11/2026.

## Installation sur un nouveau poste (Windows)

Toutes les commandes se tapent dans PowerShell.

### 1. Installer les prérequis

- [Git](https://git-scm.com/download/win)
- [Python](https://www.python.org/downloads/) 3.14 (version utilisée pour le projet) ; pendant l'installation, cocher l'ajout de Python au `PATH`
- [VS Code](https://code.visualstudio.com/)
- [Claude Code](https://claude.com/claude-code) (extension pour VS Code, avec un compte Claude)

VS Code et Claude Code sont facultatifs : ils servent à développer, pas à lancer l'agent.

Pour vérifier Git et Python :

```powershell
git --version
python --version
```

### 2. Cloner le dépôt

```powershell
git clone https://github.com/clemberl/support-agent.git
cd support-agent
```

Toutes les commandes suivantes se lancent depuis ce dossier, la racine du dépôt : le code y cherche `config.toml` et `kb/`.

### 3. Créer et activer l'environnement virtuel

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

L'invite commence alors par `(.venv)`.

Si PowerShell refuse d'exécuter le script d'activation, autoriser les scripts locaux pour son compte, puis relancer l'activation :

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### 4. Installer les dépendances

```powershell
pip install -r requirements.txt
```

### 5. Configurer les clés

```powershell
Copy-Item .env.example .env
```

Ouvrir `.env` et remplir les valeurs depuis le gestionnaire de mots de passe, sans guillemets ni espaces autour du `=`.

| Variable | Nécessaire pour |
|---|---|
| `ANTHROPIC_API_KEY` | les modèles Anthropic (Haiku, le modèle par défaut) |
| `INFOMANIAK_API_TOKEN` et `INFOMANIAK_PRODUCT_ID` | les modèles hébergés chez Infomaniak (Mistral, Apertus, Qwen) |
| `AGENT_API_KEY` | la clé d'accès à l'API de l'agent : sans elle, `POST /ask` refuse toute demande |
| `JSM_CLOUD_ID` et `JSM_API_TOKEN` | l'écriture dans JSM : identifiant du site Atlassian et jeton d'un compte aux droits limités |
| `JSM_SITE` | l'adresse du site Atlassian, gardée comme repère : le code ne la lit pas |

Pour écrire dans JSM, indiquer aussi dans `config.toml` (section `[JSM]`) les identifiants de son projet de service (`service_desk_id`) et du type de demande (`request_type_id`).

`AGENT_API_KEY` ne vient d'aucun service : on la génère soi-même, puis on la colle dans `.env`. Cette commande affiche une clé aléatoire :

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Le fichier `.env` n'est jamais versionné. Le modèle utilisé se choisit dans `config.toml` (ligne `llm`).

### 6. Lancer l'API et vérifier

```powershell
python -m uvicorn api:app --app-dir src
```

Ouvrir http://127.0.0.1:8000/docs, cliquer sur « Authorize » (le cadenas), coller la valeur de `AGENT_API_KEY` prise dans `.env`, puis valider avec « Authorize » et fermer. Déplier ensuite `POST /ask`, cliquer sur « Try it out », puis envoyer :

```json
{"question": "Comment demander ma rente ?"}
```

L'installation est réussie si la réponse contient un texte et des sources (`KB-...`). Cet appel au modèle est payant.

Réponses d'erreur : 401 (« Clé d'accès invalide ») si la clé est absente ou fausse ; 500 (« Clé d'accès non configurée ») si `AGENT_API_KEY` est vide dans `.env` du serveur.

`Ctrl+C` arrête l'API.

### 7. Lancer l'agent avec ses outils

```powershell
$env:PYTHONPATH = "src"
python -c "from repondre import repondre_avec_outil; print(repondre_avec_outil('Comment demander ma rente ?').texte)"
```

La première ligne indique à Python où trouver le code, jusqu'à la fermeture du terminal. Avant chaque écriture, l'agent affiche sa proposition : `o` l'écrit dans JSM, toute autre réponse la refuse. L'appel au modèle est payant. À utiliser avec un projet JSM de démonstration et des questions fictives.

### 8. Lancer les tests

```powershell
python -m pytest
```

Les tests remplacent le modèle et JSM par des faux : aucun appel réel. Ils vérifient ce que fait le code (masquage, clé d'accès, outils, confirmation), pas que le modèle obéit à ses consignes : cela se mesure au banc, avec les questions pièges.

## Structure du dépôt

| Élément | Contenu |
|---|---|
| `kb/` | la base de connaissances : 10 fiches Markdown avec un en-tête (identifiant, titre, source, date de vérification) |
| `eval/` | le banc de questions : 20 demandes (`questions.yaml`) et 3 pièges (`pieges.yaml`) avec leur corrigé, que l'agent ne lit pas, la grille de notation et la consigne du juge |
| `src/` | le code : la route `POST /ask` (`api.py`), la réponse du modèle et les outils (`repondre.py`), le seul accès à JSM (`tickets.py`), le masquage (`masquage.py`), le banc et sa notation |
| `tests/` | les tests automatisés (pytest) |
| `resultats/` | les réponses et les notes du banc, un dossier par version : [v0.1](resultats/v0.1/tableau.md), [v0.2](resultats/v0.2/tableau.md) |
| `docs/` | la [matrice des droits](docs/gouvernance/matrice-des-droits.md), le [registre des risques](docs/risk-register.md), le [runbook du banc](docs/runbook-banc.md) et les schémas d'architecture ([vue technique](docs/architecture/vue-technique.svg), [parcours de `POST /ask`](docs/architecture/parcours-ask.svg)) |
| `config.toml` | le choix du modèle et les réglages de chaque fournisseur |
| `requirements.txt` | les dépendances Python, en versions figées |
| `.env.example` | le modèle du fichier `.env`, sans aucune clé |
