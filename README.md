# support-agent

Agent de support IA pour une caisse de compensation : il répond aux questions des assurés à partir d'une base de connaissances et cite ses sources. Remplacez les fiches par les vôtres et choisissez le modèle dans un fichier de configuration. Le contenu de ce dépôt (fiches, questions) est rédigé pour la démonstration. Les fiches citent en tête leur source publique ou signalent qu'elles sont fictives. Aucune donnée réelle de client. Version 0.1, en cours de mesure.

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

Le fichier `.env` n'est jamais versionné. Le modèle utilisé se choisit dans `config.toml` (ligne `llm`).

### 6. Lancer l'API et vérifier

```powershell
python -m uvicorn api:app --app-dir src
```

Ouvrir http://127.0.0.1:8000/docs, déplier `POST /ask`, cliquer sur « Try it out », puis envoyer :

```json
{"question": "Comment demander ma rente ?"}
```

L'installation est réussie si la réponse contient un texte et des sources (`KB-...`). Cet appel au modèle est payant.

`Ctrl+C` arrête l'API.

## Structure du dépôt

| Élément | Contenu |
|---|---|
| `kb/` | la base de connaissances : 10 fiches Markdown avec un en-tête (identifiant, titre, source, date de vérification) |
| `eval/` | le banc de questions, `questions.yaml` : 20 demandes de test avec leur corrigé, que l'agent ne lit pas |
| `src/` | le code : la route `POST /ask` (`api.py`), la réponse du modèle (`repondre.py`, avec une version LangChain), le banc (`banc.py`) et la préparation de la notation |
| `resultats/` | les réponses et les notes du banc ; la synthèse est dans [`tableau.md`](resultats/tableau.md) |
| `docs/` | la gouvernance, dont le [registre des risques](docs/risk-register.md) |
| `config.toml` | le choix du modèle et les réglages de chaque fournisseur |
| `requirements.txt` | les dépendances Python, en versions figées |
| `.env.example` | le modèle du fichier `.env`, sans aucune clé |
