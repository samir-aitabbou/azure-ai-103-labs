# Module : Intégrer des outils personnalisés à votre agent
Parcours 2 — Develop AI agents on Azure
Domaine AI-103 : Implement generative AI and agentic solutions
Compétence : "Integrate agent tools, including APIs, knowledge stores, search,
content understanding, and custom functions"

## Objectifs
- Avantages des outils personnalisés
- Options d'implémentation (fonctions, OpenAPI, Azure Functions, MCP…)
- Créer un agent avec des outils personnalisés (Foundry Agent Service)

---

## 1. Introduction
- Outils INTÉGRÉS (connaissances, code) = puissants mais génériques.
- Outil PERSONNALISÉ = TON code, ou un service / une API TIERS, pour des tâches
  que le modèle ne peut pas faire seul (accéder à TES données, agir dans TES systèmes).
- Scénario : commerce de détail, support débordé par des questions répétitives
  → agent FAQ + outils perso pour RECHERCHER LES COMMANDES clients
  → l'équipe se concentre sur les cas complexes.
- Bénéfices annoncés : productivité, précision, solutions sur mesure.
- Déjà pratiqué (parcours 1) : get_time / get_plafond = fonctions perso,
  mais boucle gérée par MON code (≠ Agent Service).

---

## 1. Introduction
- Outils INTÉGRÉS (connaissances, code) = puissants mais génériques.
- Outil PERSONNALISÉ = TON code, ou un service / une API TIERS, pour des tâches
  que le modèle ne peut pas faire seul (accéder à TES données, agir dans TES systèmes).
- Scénario : commerce de détail, support débordé par des questions répétitives
  → agent FAQ + outils perso pour RECHERCHER LES COMMANDES clients
  → l'équipe se concentre sur les cas complexes.
- Bénéfices annoncés : productivité, précision, solutions sur mesure.
- Déjà pratiqué (parcours 1) : get_time / get_plafond = fonctions perso,
  mais boucle gérée par MON code (≠ Agent Service).

---

## 2. Pourquoi des outils personnalisés
| Bénéfice | Détail |
|---|---|
| Productivité | Automatiser les tâches répétitives, fluidifier les workflows |
| Précision | Sorties exactes et constantes (moins d'erreurs humaines) |
| Sur mesure | Répondre aux besoins MÉTIER spécifiques |

### Fonctionnement (exemple météo d'une station de ski)
Question → l'agent DÉCIDE qu'il a un outil adapté → appelle l'outil (API météo)
→ l'outil renvoie le rapport → l'agent répond.

### Scénarios types (= "système interne de l'entreprise" → outil perso)
| Secteur | Système connecté | Actions de l'agent |
|---|---|---|
| Support client (retail) | CRM | Historique des commandes, remboursements, suivi de livraison |
| Gestion des stocks (industrie) | Système d'inventaire | Niveaux de stock, prévision, commandes fournisseurs |
| Santé | Planning / dossiers patients | Créneaux, rappels |
| Support IT | Ticketing + base de connaissances | Résoudre, escalader, suivre les tickets |
| E-learning | LMS | Recommander des cours, suivre la progression |
RÈGLE : accès à un système INTERNE / action MÉTIER → outil personnalisé
(les outils intégrés ne connaissent pas tes systèmes).

---

## 3. Options d'implémentation (⭐ CŒUR DE L'EXAMEN)
| Option | Principe | Où s'exécute l'outil | Idéal pour |
|---|---|---|---|
| **Function calling** (fonction perso) | On DÉCRIT la fonction (nom, description, paramètres) ; l'agent renvoie QUELLE fonction appeler avec QUELS arguments | Dans TON application (côté client) | Logique perso dans ton code, n'importe quel langage |
| **OpenAPI 3.0** | On fournit la SPÉCIFICATION d'une API HTTP existante ; Foundry mappe paramètres et réponses | L'API externe, appelée par l'agent (côté service) | Brancher une API REST EXISTANTE, intégration standard et évolutive |
| **Azure Functions** | Fonction serverless événementielle ; **triggers** (QUAND elle s'exécute) + **bindings** (connexions simplifiées aux données en entrée/sortie) | Dans Azure (serverless) | Code perso hébergé, événementiel, peu d'infrastructure |
| **Azure Logic Apps** | Workflows low-code / no-code avec connecteurs | Dans Azure (workflow) | Connecter apps, données, services SANS (ou presque) coder |
(+ serveurs **MCP** : outils standardisés réutilisables, module suivant)

### Scénarios d'examen → réponse
| Besoin | Option |
|---|---|
| L'entreprise a déjà une API REST documentée (Swagger/OpenAPI) | OpenAPI |
| Logique métier dans le code de l'application cliente | Function calling |
| Code perso à héberger sans gérer de serveur, déclenché par des événements | Azure Functions |
| Relier des services (e-mail, SharePoint, CRM…) sans écrire de code | Logic Apps |
| Outil réutilisable par plusieurs agents via un protocole standard | MCP |

### Lien avec mes labs
- get_time / get_plafond (parcours 1) = FUNCTION CALLING : le modèle renvoyait
  function_call + arguments, MON code exécutait, puis function_call_output.

### Outil OpenAPI dans le portail (nouveau Foundry)
- Champs : Name, Description (le modèle s'en sert pour CHOISIR l'outil),
  Authentication (Anonymous / API key / Managed identity), CONNECTION, schéma OpenAPI 3.0+.
- CONNECTION obligatoire même en anonyme : ressource du PROJET qui décrit le service
  (URL) et l'authentification (ex. clé API stockée de façon sécurisée) ;
  réutilisable et gouvernée centralement.
- Avertissement : services tiers via OpenAPI = produits non-Microsoft
  (données hors frontière de conformité).
- Portail : onglet Custom = OpenAPI tool, MCP, A2A. PAS de "Function" dans le portail
  → une fonction s'exécute dans l'application, elle se déclare en CODE (SDK).
- Nom de connexion réel : `wttr_in` (tiret bas ; le tiret n'est pas accepté ou a été
  converti par le portail).

### Résultat — outil OpenAPI (weather-agent)
- Playground : openapi_call → openapi_call_output → message ; météo réelle de Chamonix ✅
  → l'agent appelle l'API EXTERNE lui-même (côté service), aucune boucle côté client.
- Piège : le script répondait "Je consulte la météo…" sans appel d'outil car la version
  ENREGISTRÉE (v1) n'avait pas l'outil. Le PLAYGROUND teste le BROUILLON, les appels API
  utilisent la dernière version ENREGISTRÉE → toujours "Save" (nouvelle version).
- Le YAML de l'agent est visible dans le portail : onglet YAML à côté de Chat.
- Après Save (v2) : script → ['openapi_call', 'openapi_call_output', 'message'] ✅
  "2 °C, chutes de neige modérées à fortes, visibilité 7 km" (données réelles wttr.in).
| | Function calling | OpenAPI |
|---|---|---|
| Items | function_call → MON code → function_call_output | openapi_call → openapi_call_output (Foundry) |
| Qui appelle le service | Mon application | L'agent (côté service) |
| Code client | Boucle d'exécution | Aucun (1 seul responses.create) |
| Config | Schéma déclaré en CODE | Spec OpenAPI + connexion (portail) |

---

## Exercice du module — astronomy-agent (functions en code, SDK) ✅ 20/11

**Dossier :** `exercise-astronomy/` (agent.py, functions.py, data/, .env local)
**Venv :** `~/azureAi/venv-agents` (azure-ai-projects==2.3.0, openai<3) ; `az` lié par symlink depuis l'ancien venv
**Lancer (depuis le dossier, car functions.py lit data/ en chemin relatif) :**
`source ~/azureAi/venv-agents/bin/activate && python agent.py`

### Ce que fait le code (6 étapes)
1. `AIProjectClient(endpoint, DefaultAzureCredential())` puis `project_client.get_openai_client()`
2. Définit 3 `FunctionTool(name, description, parameters=JSON Schema, strict=True)`
3. `project_client.agents.create_version(agent_name, definition=PromptAgentDefinition(model, instructions, tools=[...]))` → agent **créé en code** (version 1)
4. `conversations.create()` → `conversations.items.create(message user)` → `responses.create(conversation, input=[], agent_reference)`
5. Pour chaque item `function_call` : **notre code** exécute la fonction Python → `FunctionCallOutput(call_id, output)` → nouveau `responses.create(conversation, input=input_list, agent_reference)`
6. `agents.delete_version(agent_name, agent_version)` (dans un `finally`)

### Résultats
| Prompt | Appels d'outils | Résultat |
|---|---|---|
| Prochain événement visible en Amérique du Sud + coût 5 h premium normal | `next_visible_event` + `calculate_observation_cost` **en parallèle** (même tour) | Geminids, 1 875 $ (300 × 5 × 1,25) |
| « Generate that information in a report for Bellows College » | `generate_observation_report` (6 arguments déduits de la conversation) | fichier `report_geminids_…txt` créé |

### Points d'examen
- **Function tool** : l'agent ne fait que **demander** l'appel (`function_call`, avec name, arguments et call_id). C'est **le client** qui exécute la fonction et renvoie `function_call_output` avec le **même call_id**.
- La fonction est choisie à partir de `name` + `description` + JSON Schema. Il faut donc des descriptions précises, avec des exemples de valeurs.
- `strict=True` impose `additionalProperties: false` et tous les champs dans `required`.
- Il faut renvoyer les outputs **dans la même `conversation`**. Avec `previous_response_id`, on obtient l'erreur *"No tool output found for function call"* au message suivant.
- L'`input_list` est recréée **à chaque tour**.
- Le modèle peut appeler **plusieurs fonctions dans un seul tour** : il faut toutes les exécuter et toutes les renvoyer.
- Le contexte de la conversation sert à remplir les arguments des appels suivants (mémoire côté service).
- Différence avec l'outil OpenAPI (weather-agent) : là, c'est **Foundry** qui exécute l'appel HTTP (`openapi_call`), et non notre code.
- Un agent peut être créé dans le portail (puis Save → version) **ou** en code (`create_version`). Dans les deux cas, on l'appelle avec `agent_reference`.

### Pièges rencontrés
- `ImportError PromptAgentDefinition` → mauvais venv (ancien SDK) → utiliser venv-agents.
- `Azure CLI not found on path` → `az` installé dans l'autre venv → `ln -s ~/azureAi/venv/bin/az ~/azureAi/venv-agents/bin/az` + `hash -r`.
- Le modèle a lu « 12-14 » comme « du 12 au 14 décembre » → les fonctions doivent renvoyer des formats non ambigus (ISO `2026-12-14`).
