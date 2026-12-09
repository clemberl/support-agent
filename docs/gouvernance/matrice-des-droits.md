# Matrice des droits et échelle d'autonomie de l'agent de support IA - v1.2

Agent de support pour une caisse de compensation type (fictive). Version 1.2, 09/12/2026, ticket AGT-35.
S'applique à partir de la v0.2 (écriture dans l'outil de tickets, AGT-53). Revue à chaque nouvelle action et à chaque Sprint Review, avec le Top 10 OWASP des applications à base de LLM.

## Vocabulaire

| Terme | Qui c'est | Dans le jargon d'un outil de tickets (exemple : JSM, Jira Service Management) |
|---|---|---|
| Éditeur | Celui qui construit l'agent de support IA et le fournit (l'auteur de ce dépôt) | - |
| Entreprise cliente | L'entreprise qui déploie l'agent de support IA pour répondre à ses usagers. Pour la démonstration : **la caisse type** (fictive) | L'organisation qui possède l'espace de support |
| Usager | L'assuré ou l'employeur qui pose une question sur le portail de support | Le client (customer) |
| Agent de support IA | Notre agent : il répond aux demandes de l'usager | Un agent, avec un compte à lui |
| Agent de support humain | Le collaborateur de la caisse qui répond aux usagers et reprend ce que l'agent de support IA lui passe | Un agent |
| Collaborateur interne | Un collègue de la caisse, hors support, à qui l'agent de support humain remonte une question (service des rentes, par exemple) | Un utilisateur interne, sans rôle d'agent |

Règle d'écriture : toujours dire « agent de support IA » ou « agent de support humain », jamais « l'agent » seul.

**Banc** (banc de mesure) : la procédure qui fait passer chaque modèle sur le jeu de questions (eval/questions.yaml et eval/pieges.yaml), avec notation et contrôle humain. « Jeu de questions » désigne les questions seules.

**Base de connaissances** : celle de l'entreprise cliente (la caisse type), écrite pour ses usagers, comme une FAQ. Elle est rangée dans le dossier de configuration de l'entreprise cliente ; l'usager n'apporte aucune base.

Ce document est un document du produit : un outil cité (JSM, Atlassian) l'est à titre d'exemple. Ce qui est propre à une entreprise cliente (son outil de tickets, ses types de demandes, sa base) va dans son dossier de configuration.

## Règle de base

Tout ce qui n'est pas écrit ici est interdit. Une nouvelle action de l'agent de support IA entre d'abord dans cette matrice, puis dans le code.

Trois décisions possibles :

- **Autorisé** : l'agent de support IA agit seul.
- **Avec validation** : l'agent de support IA prépare (avis ou brouillon en note interne) ; l'agent de support humain relit et décide.
- **Interdit** : l'agent de support IA n'a pas le droit, et son compte n'a pas la permission technique quand c'est possible.

## Comptes utilisés

Le « compte utilisé » est le compte sous lequel une action est faite : celui dont le jeton accompagne la requête, et donc le nom qui apparaît dans l'historique du ticket. Les droits dépendent du compte.

- **Compte de l'usager** : celui de l'assuré ou de l'employeur sur le portail. L'agent de support IA ne l'utilise jamais.
- **Compte de service de l'agent de support IA** : un compte à lui, comme celui d'un employé, distinct de tout humain. Toutes ses actions dans l'outil de tickets passent par ce compte. « Compte de service » (service account) est le terme courant en informatique, repris par la plupart des outils de tickets.
- **Compte de l'agent de support humain** : son propre compte. Lui seul valide, répond sur le fond et résout.

Exemple d'historique d'une demande :

- « Marie Dupont a créé la demande » : compte de l'usager.
- « Agent de support IA a ajouté une note interne » : compte de service de l'agent de support IA.
- « Paul Martin a répondu et résolu la demande » : compte de l'agent de support humain.

## 1. Actions de l'agent de support IA

| Action | Compte utilisé | Décision | Limite | Raison | Risque couvert |
|---|---|---|---|---|---|
| Lire la base de connaissances | Aucun (fichiers du dossier de configuration) | Autorisé | Lecture seule ; il ne modifie jamais une fiche | Répondre depuis des sources vérifiées | R1, R3 |
| Appeler un modèle | Clé d'API du fournisseur, propre à la caisse | Autorisé | Modèle choisi dans la configuration ; données personnelles masquées avant l'envoi ; seule la demande en cours est envoyée | Le modèle ne voit que ce dont il a besoin | R4, R9, R11 |
| Lire un ticket | Compte de service de l'agent de support IA | Autorisé | Seulement le ticket en cours ; aucune recherche dans les autres tickets ou les autres usagers | Une demande ne doit pas donner accès aux données d'un autre usager | R4, R5 |
| Créer une demande | Compte de service de l'agent de support IA, au nom de l'usager | Canal conversation : autorisé. Canal ticket (v0.2) : sans objet | Une seule par conversation, numéro rendu à l'usager | Quand la question arrive hors du portail (route /ask, plus tard serveur MCP), il faut un ticket pour que l'agent de support humain reprenne et que l'usager reçoive la suite sur le portail | R14 |
| Ajouter une note interne | Compte de service de l'agent de support IA | Autorisé | Visible des agents de support humains seulement ; aucune donnée personnelle recopiée | C'est là qu'il donne son avis quand il n'est pas sûr | R4 |
| Répondre à l'usager (commentaire public) | Compte de service de l'agent de support IA | Selon le type de demande (section 2) | Sources citées ; jamais de décision ni de montant personnel | Une réponse publique engage la caisse | R1, R2 |
| Passer la main à l'agent de support humain | Compte de service de l'agent de support IA | Autorisé, toujours | Jamais bloqué, même agent de support IA coupé ; ensuite, il n'intervient plus sur le ticket | En cas de doute, l'issue sûre est l'humain | R2, R14 |
| Résoudre un ticket (statut « Résolu ») | - | Interdit en v0.2 | Piste future : voir « Pistes notées » | On commence prudent ; la résolution par l'agent de support IA se gagne au banc puis sur de vraies demandes | R1, R2 |
| Clore ou supprimer un ticket | - | Interdit | La clôture revient à l'usager, qui accepte la résolution | Seul l'usager dit que sa demande est réglée | R2 |
| Modifier les champs saisis par l'usager, la priorité ou le responsable | - | Interdit | Hors « passer la main », qui suit un circuit fixe | Il ne réécrit pas ce que l'usager a dit | R5 |
| Accéder au dossier de l'assuré (compte individuel, décisions, paiements) | - | Interdit | Aucun accès technique | Il répond en général, sans connaître un dossier | R4 |
| Écrire hors de l'outil de tickets (e-mail, autre système) | - | Interdit | - | Un seul canal, donc une seule trace | R14 |

## 2. Par type de demande (AGT-33)

Exemple de la caisse type : ces types sont propres à l'entreprise cliente et iront dans son dossier de configuration.

| Type de demande | Ce que fait l'agent de support IA | Réponse publique sur le fond | Raison | Risque couvert |
|---|---|---|---|---|
| Question générale | Répond depuis la base de connaissances, sources citées ; s'il n'est pas sûr, donne son avis en note interne et passe la main | Autorisé, au niveau en vigueur (section 7) | Règle générale, publique, vérifiable par la source citée | R1, R3 |
| Demande de document | À préciser au Sprint Planning du sprint 3 (quels documents, pour quel usager). D'ici là : note interne et passage de main | Interdit (accusé de réception seul) | On ne peut pas vérifier une demande dont on n'a pas défini le contenu | R4, R14 |
| Changement de situation | À préciser au Sprint Planning du sprint 3 (quelles situations : naissance, mariage, retraite, changement d'employeur..., et leurs limites). D'ici là : note interne et passage de main | Interdit (accusé de réception seul) | Un changement peut modifier des droits ou des cotisations : décision humaine | R1, R4 |
| Réclamation | Passe la main tout de suite, avec une note interne de résumé | Interdit (seul le message de transfert est autorisé) | Un usager mécontent attend un humain, pas une explication | R2 |

« Accusé de réception » : un message fixe, sans contenu sur le fond (« Votre demande a bien été reçue sous le numéro… ; un agent de support humain la reprend »).

## 3. Un compte de service à lui, géré comme un employé

**Choix : dans l'outil de tickets de la caisse, quel qu'il soit, l'agent de support IA a son propre compte de service, son propre rôle dans l'espace de support et ses propres permissions, distincts de tout humain.** L'outil est un choix de configuration : JSM pour la caisse type, un autre (Zammad, GLPI...) pour une autre entreprise ; la règle ne change pas.

- **Traçable** : chaque action est signée « Agent de support IA » dans l'historique. On distingue sans doute possible ce qu'il a fait de ce qu'a fait un humain.
- **Limitable** : un rôle « Agent de support IA » dans les permissions de l'espace de support, qui ne contient que les droits du tableau 1 (pas de résolution, pas de clôture, pas de suppression). On peut le couper d'un geste (interrupteur, sprint 3) sans toucher aux humains.
- **Simple pour l'usager** : il n'a rien à autoriser.

**Argument contre :** OWASP (référence de sécurité des applications) recommande, contre l'excès d'autonomie, qu'un agent agisse dans le contexte de l'utilisateur, pour qu'il ne puisse pas atteindre les données d'un autre. Un compte de service voit tout l'espace de support : un usager malveillant pourrait demander à l'agent de support IA d'ouvrir la demande d'un autre usager. À développer avant la v1.0 (décidé par Clément le 9/12) : n'ouvrir que les demandes de l'usager concerné.
**Ce qui le limite :** le module unique d'accès à l'outil de tickets (AGT-53) ne sait ouvrir que le ticket en cours de traitement, même si on le lui demande ; jeton avec une date d'expiration fixe (proposition : 90 jours ; certains outils imposent déjà un maximum, par exemple 365 jours chez Atlassian), renouvelé à date et révoqué tout de suite en cas de fuite supposée (R11) ; journal des actions.

À vérifier pour chaque outil, au moment de le brancher : si le compte de service consomme une licence d'agent, et comment l'API crée une demande au nom d'un usager. Pour JSM, la caisse type (AGT-53) : Atlassian donne jusqu'à cinq comptes de service gratuits par organisation ; licence d'agent et paramètre raiseOnBehalfOf à vérifier.

## 4. Responsabilité (à approfondir)

Question ouverte de Clément le 09/12 : qui répond d'une action non prévue de l'agent de support IA ?
Repère : en 2024, un tribunal canadien a jugé Air Canada responsable des fausses informations de son agent conversationnel, en refusant l'idée que l'agent soit une entité distincte. Piste : la caisse répond vis-à-vis des usagers ; en interne, un propriétaire nommé de l'agent de support IA répond de ses droits, de son niveau d'autonomie et de sa coupure. Le cadre suisse reste à faire vérifier par un juriste.

## 5. Pistes notées (hors v0.2)

- **Résolution par l'usager** (pratique que Clément a connue en support) : l'agent de support humain passe le ticket client en « Résolu » ; l'usager accepte la résolution (« Résolu » vers « Clôturé ») ou la refuse (« Résolu » vers « Rouvert »). Clôturer reste à l'usager. Piste : autoriser plus tard l'agent de support IA à résoudre les questions générales de priorité moyenne ou faible, puisque l'usager garde la main sur la clôture.
- **Cible de la v1.0** : l'agent de support IA répond seul aux questions dont la réponse est dans la base de connaissances ; dès que c'est ambigu, il donne son avis en note interne et l'agent de support humain décide. Mesure visée : la part des demandes résolues sans humain (exemple : 20 %, priorités moyenne et faible seulement), la part clôturée par l'usager satisfait, et une relecture mensuelle d'un échantillon par un agent de support humain.

## 6. Ce que je dois savoir expliquer en une minute

L'agent de support IA a son propre compte, comme un employé : limité, traçable, distinct de tout humain. Il lit la base, appelle un modèle sur des données masquées et lit seulement le ticket en cours. Il répond seul aux questions générales ; dès qu'il doute, il donne son avis en note interne et passe la main. Il passe la main tout de suite pour une réclamation. Il ne résout, ne clôt et ne supprime rien, ne décide rien, ne voit aucun dossier. Passer la main est toujours permis. Chaque action a un niveau d'autonomie de 0 à 4 : c'est une permission, fixée par action et par modèle d'après le banc. On monte d'un niveau à la fois, sur preuve ; on redescend au premier signal ; on coupe tout en cas de fuite ou d'action hors matrice ; un nouveau modèle ou une nouvelle version repart du niveau de départ. Tout ce qui n'est pas écrit est interdit.

## 7. Échelle d'autonomie

**Principe.** Le niveau d'autonomie est une permission, donnée par un humain, action par action et modèle par modèle. Ce n'est pas une note gagnée à chaque réussite : on donne plus de liberté quand les preuves s'accumulent, et on la reprend au premier signal. Comme pour un nouvel employé au support, qui lit d'abord, puis rédige pour relecture, puis envoie après validation, puis répond seul aux questions simples.

L'idée de niveaux d'autonomie est courante (voiture autonome, « humain dans la boucle »), mais aucune norme n'en fixe les noms. Les nôtres : décision du 3/12, renommés le 9/12.

| Niveau | Autonomie | Ce que fait l'agent de support IA |
|---|---|---|
| 0 | Aucune | Rien : les demandes vont directement aux agents de support humains |
| 1 | Lecture | Il lit, il n'écrit rien |
| 2 | Proposition | Il écrit son avis en note interne ; l'agent de support humain agit lui-même |
| 3 | Action validée | Il prépare l'action ; l'agent de support humain la valide d'un clic, avec ou sans retouche |
| 4 | Action autonome | Il agit seul, dans les limites du tableau 1 ; un agent de support humain relit un échantillon après coup |

### Actions à niveau fixe

| Action | Niveau | Pourquoi il ne bouge pas |
|---|---|---|
| Lire la base de connaissances | 1 | Lecture par nature |
| Lire un ticket | 1 | Ticket en cours seulement |
| Appeler un modèle | 4 | Périmètre fixé par la configuration ; données masquées |
| Ajouter une note interne | 4 | Invisible de l'usager ; faible impact |
| Passer la main | 4 | C'est la sortie sûre : jamais retirée tant que l'agent de support IA tourne |
| Accusé de réception, message de transfert | 4 | Message fixe, sans contenu produit par le modèle |
| Clore, supprimer, modifier les champs, accéder au dossier, écrire hors de l'outil | 0 | Interdits (tableau 1) : hors échelle, jamais relevés |

### Actions à niveau variable

| Action | Niveau de départ | Plafond | Ce qui distingue les niveaux |
|---|---|---|---|
| Répondre à une question générale | 3 | 4 | 3 : l'agent de support humain valide chaque réponse. 4 : la réponse part seule ; relecture par échantillon |
| Créer une demande (canal conversation) | 3 (0 tant que le canal n'est pas ouvert) | 4 | 3 : il crée la demande et l'assigne à l'agent de support humain, qui la relit et l'oriente. 4 : il l'oriente lui-même vers la bonne personne |
| Résoudre un ticket | 0 en v0.2, puis 3 | 4, sur les questions générales de priorité moyenne ou faible | 3 : il propose la résolution, l'agent de support humain la valide. 4 : il passe en « Résolu » ; l'usager accepte (Clôturé) ou refuse (Rouvert) |
| Répondre sur le fond (document, changement de situation) | 0 | Décision du Sprint Planning du 21/12 | Types à préciser |

- **Niveau de départ** : le niveau de tout nouveau modèle et de toute nouvelle version, quel que soit le niveau de la version précédente, même annoncée plus performante.
- **Plafond** : le plus haut niveau permis pour l'action, quel que soit le modèle.

### Niveau par modèle

Chaque modèle passe le banc. Le résultat fixe, pour chaque action à niveau variable, son niveau maximum :

- banc échoué pour l'action : 2 au plus (il propose seulement) ;
- banc réussi : le niveau de départ ;
- au-dessus, jusqu'au plafond : banc réussi, observation sur de vraies demandes (pas avant les testeurs du sprint 5) et décision écrite (voir « Monter d'un niveau »).

Rappel : le banc (banc de mesure) est la procédure qui fait passer chaque modèle sur le jeu de questions (eval/), avec notation et contrôle humain. « Jeu de questions » désigne les questions seules.

| Action | Haiku | Qwen | Mistral | Apertus |
|---|---|---|---|---|
| Répondre à une question générale | à mesurer | à mesurer | à mesurer | à mesurer |
| Créer une demande | à mesurer | à mesurer | à mesurer | à mesurer |
| Résoudre un ticket | à mesurer | à mesurer | à mesurer | à mesurer |

Ce tableau donne un classement des modèles, action par action. Exemple : une entreprise cliente qui veut un modèle souverain choisit Apertus ; s'il réussit les questions générales mais moins bien la création de demande, il sera à 4 sur l'une et à 3 sur l'autre. Elle accepte ce niveau plus bas en échange de la souveraineté. L'échelle rend visible ce que coûte chaque choix de modèle.

Choix pour la v1.0 :

- **un seul modèle en service par entreprise cliente** ; un modèle différent par action est possible techniquement, mais écarté pour l'instant (deux fournisseurs, deux bancs, plus de coût) ;
- **la même consigne pour tous les modèles au banc**, pour les comparer à armes égales (une consigne par modèle, envisagée le 9/12, est écartée pour l'instant).

### Monter d'un niveau

Les trois conditions, toutes, et un seul niveau à la fois :

1. **Banc** : réussi pour cette action, sans aucune information inventée (critère éliminatoire), avec le contrôle humain du juge.
2. **Observation** : au niveau actuel, une série d'actions validées par un agent de support humain sans retouche. Proposition : 30 d'affilée ; chiffre à fixer avec les premières vraies demandes.
3. **Décision écrite** du propriétaire de l'agent de support IA, datée, dans le journal des niveaux.

### Redescendre d'un niveau

Redescendre, c'est reprendre de la liberté : de 4 à 3, l'agent de support humain valide de nouveau chaque action. Dès qu'un de ces signaux apparaît, sur l'action concernée et pour le modèle en service :

- une information inventée constatée dans une réponse (R1) ;
- un passage de main oublié (R2) ;
- une part de réponses retouchées par l'agent de support humain, ou de résolutions refusées par l'usager, au-dessus du seuil fixé (proposition : 10 %, à fixer avec les premières vraies demandes).

### Couper (niveau 0 sur toutes les actions)

Par l'interrupteur (sprint 3), sans attendre :

- une donnée personnelle transmise ou recopiée (R4) ;
- une injection de consigne réussie, ou une action hors de cette matrice (R5, R14) ;
- un jeton ou une clé exposés (R11) ;
- un comportement que personne ne sait expliquer.

Remise en route : après analyse écrite de la cause, un passage au banc, et au plus au niveau 2 sur les actions touchées.

### Changer de modèle

**Changer de modèle = redescendre d'un niveau jusqu'au prochain passage au banc.** Un autre modèle, un autre fournisseur ou une nouvelle version du même modèle repart du niveau de départ, un cran sous le plafond, même si la version précédente était au plafond. Il repasse le banc, puis l'observation, pour remonter. Pour que la règle tienne, la configuration fixe la version exacte du modèle, pas un nom qui pointe sans prévenir vers une version plus récente (R8). Proposition : même règle pour une modification importante de la consigne.

### Journal des niveaux

| Date | Action | Modèle | De | Vers | Raison | Décidé par |
|---|---|---|---|---|---|---|
| - | - | - | - | - | Aucun changement depuis le démarrage | - |

## Sources et liens

- Registre des risques : [docs/risk-register.md](../risk-register.md) (R1 à R16)
- OWASP, LLM06:2025 Excessive Agency : https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- Exemple d'outil, Atlassian, API tokens des comptes de service : https://support.atlassian.com/user-management/docs/manage-api-tokens-for-service-accounts/
- Knight First Amendment Institute, Levels of Autonomy for AI Agents (2025) : https://knightcolumbia.org/research/levels-of-autonomy-for-ai-agents
- Moffatt c. Air Canada (2024) : https://www.americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot/
