# support-agent

Agent de support IA pour une caisse de compensation : il répond aux questions des assurés à partir d'une base de connaissances et cite ses sources. Remplacez les fiches par les vôtres et choisissez le modèle dans un fichier de configuration. Le contenu de ce dépôt (fiches, questions) est rédigé pour la démonstration. Les fiches citent en tête leur source publique ou signalent qu'elles sont fictives. Aucune donnée réelle de client.

**Résultats v0.1** (20 questions, note sur 2, consigne pas encore travaillée). Hébergés en Suisse chez Infomaniak : Qwen3.8 (bêta) 1,15, Mistral Small 4 0, Apertus v1.5 (bêta) 0. Hébergé hors de Suisse : Claude Haiku 5.5 0,90. Méthode et limites : [tableau.md](resultats/tableau.md).

**Pas encore en v0.1 :** l'agent n'ouvre pas de ticket, n'a pas de règle de passage de main, et la route `/ask` n'a pas d'authentification. Détail : [registre des risques](docs/risk-register.md).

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

## Structure du dépôt

| Élément | Contenu |
|---|---|
| `kb/` | la base de connaissances : 10 fiches Markdown avec un en-tête (identifiant, titre, source, date de vérification) |
| `eval/` | le banc de questions, `questions.yaml` : 20 demandes de test avec leur corrigé, que l'agent ne lit pas |
| `src/` | le code : la route `POST /ask`, protégée par une clé d'accès (`api.py`), la réponse du modèle (`repondre.py`, avec une version LangChain), le banc (`banc.py`) et la préparation de la notation |
| `resultats/` | les réponses et les notes du banc ; la synthèse est dans [`tableau.md`](resultats/tableau.md) |
| `docs/` | la gouvernance, dont le [registre des risques](docs/risk-register.md), et le [runbook du banc](docs/runbook-banc.md) |
| `config.toml` | le choix du modèle et les réglages de chaque fournisseur |
| `requirements.txt` | les dépendances Python, en versions figées |
| `.env.example` | le modèle du fichier `.env`, sans aucune clé |
