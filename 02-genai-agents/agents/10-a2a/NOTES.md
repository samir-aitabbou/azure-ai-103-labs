# Parcours 2 · Module 10 — Découvrir des agents Microsoft Foundry avec A2A

**Objectifs :** comprendre le **protocole A2A** et son rôle dans l'orchestration multi-agents · concevoir des agents **découvrables** · implémenter la **découverte** et l'**appel** d'agents **distants**.
**A2A (Agent-to-Agent)** = protocole **ouvert** de **découverte + communication** entre agents, même sur des serveurs / frameworks / éditeurs différents.
| | MCP | A2A |
|---|---|---|
| Relie | agent ↔ **outils / données** | agent ↔ **autre agent** (autonome, distant) |
| Exposé par | serveur MCP (tools, resources, prompts) | serveur A2A + **Agent Card** (skills) |
Unités : définir un agent A2A (Agent Card, skills) · implémenter un **agent executor** · **héberger** un serveur A2A · **se connecter** à un agent A2A · exercice.

## 1. Introduction
- Problème : collaboration entre agents **distants / distribués** → coordination manuelle complexe.
- **A2A** = cadre **standardisé** pour la **découverte**, la **communication** et l'**exécution coordonnée** des tâches ; gère les connexions aux agents distants, **délègue** au bon agent, communication **standardisée et sécurisée**.
- Scénario blog : **routing agent** → **title agent** (titre) → **outline agent** (plan à partir du titre) → plan renvoyé à l'utilisateur = pipeline **séquentiel** avec des agents **distants** appelés via A2A.
- Module : A2A avec agents **Foundry** + **Agent Framework** ; configurer un **routing agent**, **enregistrer des agents distants**, construire un workflow coordonné.

## 2. Définir un agent A2A
- **A2A** = protocole **standard** de communication entre agents : **partager du contexte**, **invoquer les capacités** d'un autre agent, **échanger de façon sécurisée**, même entre **éditeurs / plateformes différents**.
- Avant de participer à un workflow, l'agent doit **dire ce qu'il sait faire** → **Agent Skills** exposées via une **Agent Card**.

**3 avantages :**
| Avantage | Sens |
|---|---|
| **Collaboration** | agents de différents éditeurs / plateformes partagent du contexte |
| **Choix du modèle** | ⭐ **chaque agent A2A a son propre LLM** (optimisé / fine-tuné par agent) |
| **Authentification standard** | ⭐ A2A **ne définit PAS** sa propre auth → l'agent **déclare dans son Agent Card** des schémas web standards (**OAuth 2.0, clés API**) |

**Agent Skill** (une capacité) : **id** · **name** · **description** · **tags** (découverte) · **examples** (prompts d'exemple) · **input/output modes** (text, JSON…).
**Agent Card** (« carte de visite numérique » récupérée par le routing agent / client) :
| Élément | Contenu |
|---|---|
| Identité | nom, description, **version** |
| **Supported interfaces** | **URL** + **binding de protocole** (**JSON-RPC, gRPC, HTTP/REST**) + version du protocole |
| **Capabilities** | **streaming**, **push notifications**, **extended Agent Card** |
| Modes I/O par défaut | types de médias principaux |
| **Skills** | liste des skills invocables |
| **Security** | schémas d'authentification acceptés (OAuth 2.0, clés API) |
→ Fonctionnement : carte publiée → **découverte automatique** → requête routée vers la bonne skill → réponse dans un format supporté. (≈ descriptions d'outils, mais pour un **agent entier**.)

Questions types : « Où un client découvre-t-il les capacités d'un agent A2A ? » → **Agent Card** · « Comment A2A gère l'authentification ? » → **schémas standards déclarés dans la carte** (pas de mécanisme propre) · « Chaque agent peut-il utiliser un modèle différent ? » → **oui** · « Élément de la carte listant JSON-RPC / gRPC / REST » → **supported interfaces (protocol binding)** · « Champ de skill facilitant la découverte » → **tags**.

## 3. Implémenter un agent executor
- **`AgentExecutor`** = **pont entre le protocole A2A et la logique métier** de l'agent ; c'est la **seule partie du serveur qui sait comment l'agent fonctionne** (Agent Card et gestion des requêtes = identiques pour tous les agents).
- Responsabilités : **exécuter** les tâches · **streamer** les réponses ou envoyer des messages · gérer l'**annulation** (si supportée).

| Méthode | Rôle |
|---|---|
| **`execute`** | lit la requête via le **`RequestContext`** (entrée, contexte de tâche) → appelle l'agent → renvoie via l'**`EventQueue`** (messages, mises à jour de tâche, **artefacts**) |
| **`cancel`** | annule une tâche en cours ; un agent simple peut indiquer « **non supporté** » |

**Flux « Hello World » :** classe de logique (renvoie une chaîne) → l'executor l'appelle → **emballe le résultat en événement** → **EventQueue** → renvoyé au demandeur.

**Executor qui encapsule un agent Foundry / Agent Framework :**
1. **`TaskUpdater`** : tâche **submitted → working**
2. **convertit le message A2A** en entrée de l'agent
3. exécute l'agent et **streame chaque mise à jour comme artefact** (résultats partiels)
4. tâche **completed** (ou **failed** si erreur)
→ États de tâche : **submitted → working → completed / failed** (+ annulée).

Questions types : « Composant qui contient la logique métier d'un agent A2A » → **AgentExecutor** · « Objet donnant accès à l'entrée de la requête » → **RequestContext** · « Canal de renvoi des résultats » → **EventQueue** · « Signaler working / completed » → **TaskUpdater** · « Résultats partiels renvoyés au client » → **artefacts** (streaming).

## 4. Héberger un serveur A2A
- Héberger = rendre l'agent accessible **en HTTP** : **exposer l'Agent Card** (découverte) · **recevoir les requêtes A2A** → les passer à l'**executor** · gérer le **cycle de vie des tâches** (streaming, interactions avec état).

| Composant | Rôle |
|---|---|
| **Agent Card** | capacités, skills, modes I/O ; ⭐ endpoint standard **`/.well-known/agent-card.json`** ; carte **étendue** possible pour les utilisateurs **authentifiés** |
| **Request Handler** | **route** les requêtes vers `execute` / `cancel` ; ⭐ gère le cycle de vie avec un **Task Store** (tâches, streaming, resubscriptions) — **obligatoire même pour un agent simple** |
| **Server Application** | framework web **Starlette** (Python) + serveur **ASGI Uvicorn** (interface réseau + port) ; expose la carte et le handler |

**5 étapes :** 1) skills + Agent Card → 2) **request handler** (executor + task store + carte) → 3) **application** + routes (carte, messages A2A) → 4) démarrer avec **Uvicorn** → 5) l'agent écoute et répond selon ses skills.
(Squelette indicatif : `DefaultRequestHandler(agent_executor, task_store=InMemoryTaskStore())` → `A2AStarletteApplication(agent_card, http_handler).build()` → `uvicorn.run(app, port=...)`.)
≈ serveur MCP FastMCP (module 3), mais expose un **agent entier**, pas des outils.

Questions types : « URL de découverte d'un agent A2A » → **`/.well-known/agent-card.json`** · « Composant qui suit les tâches et le streaming » → **Task Store** (dans le request handler) · « Serveur ASGI utilisé » → **Uvicorn** ; « framework web » → **Starlette** · « Infos supplémentaires pour les utilisateurs authentifiés » → **extended Agent Card**.

## 5. Se connecter à un agent A2A
- **Client** = pont application ↔ serveur A2A : **découvrir l'Agent Card** · **envoyer** des requêtes · **interpréter** les réponses.
- Connexion : connaître l'**URL de base** → récupérer la carte sur l'endpoint **well-known** → **initialiser le client avec la carte**.

| Requête | Comportement | Usage |
|---|---|---|
| **Non-streaming** | envoie → attend la **réponse complète** | interactions simples |
| **Streaming** | réponses **incrémentales** (asynchrones, résultats partiels) | **tâches longues**, temps réel |
→ requête = **`role`** (ex. user) + contenu ; **ID unique** par requête.

| Réponse | Nature |
|---|---|
| **Message direct** | sortie immédiate (texte, structuré) — agents simples |
| **Tâche** (task object) | tâche **en cours** → appels de **suivi** (statut / résultat), **annulation** possible |
→ le client doit gérer **les deux**.

⭐ **Agent distant comme outil :** le **routing agent** découvre chaque agent par sa carte → s'y connecte → l'expose comme **Tool** (**nom + description issus de l'Agent Card**) → son modèle choisit l'agent à appeler → message A2A → utilise la réponse. Plusieurs agents nécessaires (titre puis plan) → appels **successifs**, le résultat du 1er passé au 2e.
= synthèse : agent-comme-outil (module 8) + descriptions qui guident le choix (modules 2/8) + pipeline séquentiel (module 9), avec des agents **distants découverts par carte**.

Questions types : « Première étape d'un client A2A » → **récupérer l'Agent Card** · « Suivre une tâche longue en temps réel » → **requête streaming** · « La réponse n'est pas encore prête » → **task object** (suivi / annulation) · « D'où viennent le nom et la description de l'outil côté routing agent ? » → **de l'Agent Card**.

## Exercice — agents distants avec A2A ✅ 29/11
**Dossier :** `exercise/` · venv **`venv-a2a`** (a2a-sdk[http-server] 1.3.0, agent-framework-foundry 1.16.1, agent-framework-a2a / hosting-a2a en préversion) · `.env` : FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL=gpt-4.1-mini, ports **10007** (titre) / **10008** (plan) — vérifiés libres (VM partagée) · aucune ressource Azure créée.
**Lancer :** `source ~/azureAi/venv-a2a/bin/activate && python run_all.py` (`quit` arrête aussi les serveurs). Complété par `patch_lab.py` (11 insertions).

**Code clé :**
| Fichier | Ajout | Rôle |
|---|---|---|
| agent_definitions.py | `Agent(...)`, `AgentSkill(id, name, description, tags, examples)`, `AgentCard(..., supported_interfaces=[AgentInterface(url, protocol_binding="JSONRPC", protocol_version="1.0")], skills=[skill])` | skill + carte |
| a2a_server.py | `*create_agent_card_routes(agent_card)` → `/.well-known/agent-card.json` ; `*create_jsonrpc_routes(request_handler, "/")` | routes Starlette (+ `DefaultRequestHandler` + `InMemoryTaskStore`, uvicorn) |
| agent_executor.py | `a2a_to_run(context.message, stream=True)` → `agent.run(..., stream=True)` → artefacts → `await updater.complete()` | executor (TaskUpdater : submit → start_work → complete / failed / canceled) |
| routing_client.py | `A2ACardResolver(...).get_agent_card()` → `A2AAgent(..., agent_card=card, url=url)` → `remote.as_tool()` | découverte + client distant + agent comme outil |

**Résultat :** « title and outline about React » → RoutingAgent appelle **TitleAgent** (« Mastering React: Building Dynamic Web Apps with Ease ») puis **OutlineAgent** avec ce titre (6 sections) → réponse étiquetée ; il **n'écrit rien lui-même** (délégation pure).
**Leçons :** découverte par la carte · nom + description de l'outil = ceux de la carte · chaque agent = un serveur HTTP indépendant (pourrait être sur une autre machine / un autre framework) · `run_all.py` masque les erreurs des serveurs → lancer `a2a_server.py --agent-type title` à la main pour déboguer.
