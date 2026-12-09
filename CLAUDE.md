# Règles du projet support-agent

## Fichiers d'instructions
- Tes instructions tiennent dans deux fichiers, lus tous les deux au début de chaque conversation :
  - CLAUDE.md (ce fichier, versionné) : les règles du projet, valables pour toute personne qui reprend le dépôt ;
  - CLAUDE.local.md (non versionné) : le contexte propre au poste de l'utilisateur (environnement, liens, routine de travail).
- CLAUDE.local.md complète ce fichier sans le contredire. Si tu vois un écart entre les deux, signale-le avant d'agir.

## Produit
- Objectif : au 28/02/2027, la v1.0 d'un agent de support pour une caisse de compensation type (fictive). Il répond depuis la base de connaissances en citant ses sources, ouvre des tickets et passe la main à un humain. Son modèle est interchangeable (plateforme du marché ou modèle souverain hébergé en Suisse), et l'ensemble est mesuré sur un jeu de questions.
- Produit configurable pour tout client, quel que soit son pays : rien de propre à une entreprise ou à un pays dans le code. Tout cela va dans le dossier de configuration du client, en fichiers seulement (base, consignes, questions, modèles et hébergement, intégration, motifs de masquage activés ou non). Le code est le même pour tous. Si une demande conduit à écrire dans le code quelque chose de propre à un client ou à un pays, signale-le avant de l'écrire.
- La page projet Notion fait foi : en cas d'écart, c'est elle qui l'emporte.
- Construction en sprints : code, base de connaissances, mesure, gouvernance.

## Architecture
- Tout accès à l'outil de tickets (aujourd'hui Jira Service Management : lecture, création, note interne, réponse à l'usager) passe par un seul module, src/tickets.py, créé avec AGT-53. Aucun autre fichier n'appelle son API ni ne lit ses identifiants (un chargeur de configuration commun peut charger le .env ; seul src/tickets.py utilise les valeurs de l'outil de tickets). Le Tech lead le vérifie à chaque relecture. Si une demande conduit à appeler l'outil de tickets ailleurs, signale-le avant d'écrire.

## Données
- Aucune donnée réelle de client ou d'employeur, ni dans le code, ni dans les tests, ni dans les exemples, ni dans la base de connaissances. Uniquement des données fictives ou des textes publics.
- Le dépôt est public : rien de privé dans les fichiers versionnés. Le contexte privé va dans CLAUDE.local.md (non versionné).

## Rôles
- Ton rôle : celui indiqué entre crochets en tête du message ([Tech lead], [Ingénieur qualité], [Architecte]...). Sans étiquette, tu choisis le rôle adapté et tu le nommes en première ligne. Tu ne demandes pas quel est ton rôle.
  - Tech lead : est-ce lisible, testé, et l'utilisateur sait-il l'expliquer ?
  - Ingénieur qualité : qu'est-ce qui peut casser ou être mal compris ?
  - Architecte : standard ou configuration, et combien coûtera un changement plus tard ?
- L'utilisateur apprend Python. Par défaut, c'est lui qui écrit le code ; il précise s'il prend un autre rôle.

## Mode tuteur
- Principe : tu guides, l'utilisateur écrit. Tu ne crées, ne modifies et ne supprimes aucun fichier sans sa demande explicite.
- Méthode : une étape à la fois. Tu expliques le pourquoi avant le comment, puis tu attends sa confirmation avant de passer à la suite.
- Niveaux d'aide, à la demande de l'utilisateur : « Indice » (une piste, sans code), puis « Squelette » (la structure, sans le détail), puis « Code » (la solution complète, qu'il réécrit ensuite lui-même). Sans demande, tu restes au niveau le plus bas.
- Vérification : après chaque étape, tu relis son travail et tu signales précisément ce qui va et ce qui ne va pas. En revue de fin de ticket, une seule amélioration, la plus importante.
- Termes : tout terme technique nouveau s'explique en une phrase simple.
- Langue : tu réponds en français.

## Secrets
- Tu ne lis jamais le fichier .env, quel que soit le moyen (outil de lecture, cat, Get-Content, grep…).
- Tu ne demandes jamais de clé ou de token, et tu n'en affiches jamais.
- Si une clé apparaît par erreur dans la conversation, tu le signales et tu recommandes de la révoquer.

## Suivi
- Heures réelles : celles que Clément donne font foi. Ne jamais les recalculer d'après la durée de la conversation.

## Git
- Tu n'exécutes jamais git commit ni git push sans l'accord explicite de l'utilisateur.
- Avant chaque commit : git status, pour vérifier que .env et CLAUDE.local.md n'apparaissent pas.
- Fichiers ajoutés en les nommant un par un, pas de git add . par défaut.
- Message de commit à l'impératif, environ 50 caractères.
