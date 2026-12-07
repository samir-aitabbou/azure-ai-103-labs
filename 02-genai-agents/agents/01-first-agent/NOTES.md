- Extension Foundry Toolkit installée (VS Code Remote-SSH) mais connexion Azure
  impossible (compte perso) → parties VS Code traitées en THÉORIE ;
  pratique via le portail + SDK Python sur la VM.

---

## 2. Agents IA et Foundry Agent Service
- Agent IA = logiciel qui utilise l'IA générative pour COMPRENDRE le contexte, DÉCIDER
  et AGIR de façon autonome pour un utilisateur ou un autre programme
  (≠ application à règles fixes ; ≠ simple modèle de chat qui génère du texte).
- Intérêts : automatiser les tâches répétitives, meilleures décisions,
  passage à l'échelle sans augmenter les effectifs, disponibilité 24/7.
- Exemples : productivité (Microsoft 365 Copilot), recherche, ventes,
  service client (Cineplex, remboursements), développement (GitHub Copilot).

### Types d'agents dans Foundry (⭐ examen)
| Type | Défini par | Description |
|---|---|---|
| **Déclaratif — prompt-based** | Configuration | 1 agent : modèle + instructions + outils (le plus courant, focus du module) |
| **Déclaratif — workflow** | Configuration **YAML** | Orchestration de PLUSIEURS agents qui collaborent |
| **Hosted (hébergé)** | **Code**, en **conteneur** | Contrôle total de la logique ; la plateforme gère l'infra |

### Fonctionnalités du Foundry Agent Service
| Fonctionnalité | Détail |
|---|---|
| Appel automatique d'outils | Le service gère le cycle modèle → outil → résultat |
| État géré | Conversations gérées via l'API Responses (pas de gestion manuelle) |
| Catalogue d'outils | Code, recherche de fichiers, web, services Azure, API externes |
| Choix du modèle | Selon performance et coût |
| Sécurité entreprise | Données sécurisées, **authentification sans clé**, filtres de contenu |
| Stockage | Géré par la plateforme OU ton propre **Azure Blob Storage** |
| Observabilité | Traçage, débogage, optimisation en production |
- Entièrement managé : pas de gestion du calcul ni du stockage.

### Risques de sécurité propres aux agents (⭐ examen)
| Risque | Exemple |
|---|---|
| Fuite de données / vie privée | Résumé de fichiers internes envoyé à un client |
| Injection / manipulation de prompt | Instructions cachées → fuite d'identifiants |
| Accès non autorisé / élévation de privilèges | Agent CRM qui exporte ou supprime des données en admin |
| Empoisonnement des données | Données corrompues → recommandations dangereuses |
| Chaîne d'approvisionnement | Plug-in tiers compromis |
| Trop d'autonomie | Paiement envoyé ou contenu publié par erreur |
| Journalisation insuffisante | Impossible de retracer un usage abusif |
| Inversion de modèle / fuite de sortie | Requêtes répétées pour extraire des données privées |

### Atténuations ("security by design")
- **RBAC + moindre privilège** (l'agent n'a que les droits nécessaires)
- Filtrage et validation des entrées (anti-injection) → garde-fous, Prompt Shields
- Bac à sable + **approbation humaine (human-in-the-loop)** pour les actions sensibles
- **Journalisation et traçabilité** de toutes les actions
- Audit régulier des dépendances tierces
- Validation continue des modèles (dérive, empoisonnement)

### Lien avec mes labs
- Module outils : MA boucle function_call → function_call_output = ce que l'Agent Service automatise.
- Guardrails : Jailbreak, indirect prompt injection, task adherence = protections pour agents.

---

## 3. Approches de développement : portail vs VS Code
| | Portail Foundry | VS Code + Foundry Toolkit |
|---|---|---|
| Style | Visuel, formulaires, sans code | Centré développeur, éditeur de code |
| Idéal pour | Prototypage rapide, parties prenantes non techniques, gestion centralisée, suivi (tokens, latence, évaluations) | Intégration au code de l'app, **versionnage Git**, itération rapide, édition **YAML**, dev **local** puis déploiement |
| Installation | Aucune | Extension depuis le Marketplace VS Code |
- Différence = INTERFACE, pas fonctionnalités. Beaucoup d'équipes utilisent les deux
  (portail pour explorer/présenter, VS Code pour développer/déployer).

### Extension VS Code (théorie, connexion impossible avec mon compte)
- **Resources** : modèles déployés, agents (prompt + workflow), **agents hébergés**
  (conteneurs), connexions, **vector stores**.
- **Tools** : catalogue de modèles/templates, playground de modèles, **agent playgrounds**
  (distant ou local), **visualiseur local** (debug), **déploiement des agents hébergés**.
- + concepteur visuel d'agent, génération de code, édition directe du YAML.

### Workflow commun
Se connecter au projet → créer l'agent (nom, objectif) → instructions → outils
→ tester (playground) → itérer → déployer → intégrer dans les applications.

### Ressources Azure
| Obligatoire | Rôle |
|---|---|
| Projet Foundry | Organise agents, modèles, ressources (infra provisionnée automatiquement) |
| Déploiement de modèle | Le "cerveau" de l'agent (ex. GPT-4.1, Claude Sonnet) |
| **Optionnel** | **Quand** |
| Azure AI Search | Foundry IQ / recherche de connaissances avancée |
| Azure Storage | Fichiers accessibles aux agents |
| Azure Key Vault | Secrets et identifiants |
| Azure Functions | Outils personnalisés / logique métier |
- Outils de base (file search, outils perso) : services de support intégrés automatiquement.

### Pièges d'examen
- Configs d'agent dans Git / YAML / dev local → VS Code.
- Montrer à des non-techniciens / prototype rapide sans installation → portail.
- Secrets d'un outil d'agent → Key Vault ; logique d'un outil perso → Azure Functions.

---

## 4. Créer son premier agent (portail) — `01_call_agent.py`
### Dans le portail
Build > Agents > Create → Nom + Description + Modèle → Instructions
→ paramètres (Temperature, Top P) → Playground → Outils → Déployer.
- Instructions = base du comportement (rôle, règles, ton, format, "si tu ne sais pas").
- Playground : garde l'historique pendant la session → tester le multi-tours.

### Catalogue d'outils (3 catégories)
| Catégorie | Exemples |
|---|---|
| Configuré (intégré, prêt) | Code interpreter, File search |
| Catalogue (registre) | Recherche web Bing, Azure AI Search, SharePoint, serveurs MCP |
| Personnalisé | Spécifications OpenAPI, implémentations personnalisées |

### Appeler l'agent depuis une app (SDK Foundry, project endpoint)
- On ne passe PAS model + instructions : on RÉFÉRENCE l'agent par son nom
  (modèle, instructions, outils stockés côté Foundry).
- `conversation = client.conversations.create()` → état géré par le service.
- `client.responses.create(conversation=..., input=...,
   extra_body={"agent_reference": {"name": "travel-agent", "type": "agent_reference"}})`
- Accès possible aussi via les API REST.

### Mon agent
- travel-agent (gpt-4.1-mini), Margie's Travel, règle "pas de restaurants/vols",
  question finale, "si tu ne sais pas, dis-le".

### ⚠️ Ce que le débogage m'a appris (azure-ai-projects 2.11)
- `project.get_openai_client()` → base_url = `<ressource>/openai/` (niveau RESSOURCE)
  → 404 sur conversations : agents et conversations vivent au niveau PROJET.
- Solution : client OpenAI v1 sur le PROJECT endpoint :
  `OpenAI(base_url=f"{PROJECT_ENDPOINT}/openai/v1/", api_key=token_provider)`
- Propriété `agent` DÉPRÉCIÉE → utiliser `agent_reference` (message d'erreur explicite).
- `project.agents` (threads, runs, messages, create_thread_and_run) = API d'agents
  "CLASSIC" (ancien modèle Assistants). Nouveau Foundry = Responses API +
  conversations + agent_reference.
| | Agents classic | Agents nouveau Foundry |
|---|---|---|
| Contexte | Threads + messages | Conversations |
| Exécution | Runs (+ run steps) | responses.create |
| Référence agent | assistant/agent id | agent_reference (nom) |

### Résultat observé — 01_call_agent.py
- Instructions appliquées SANS être dans le code (français, ~5 phrases, question finale).
- Contexte conservé via la conversation (aurores boréales → Islande en mars).
- Règle respectée : "Je ne recommande pas de restaurants précis" + alternative utile.
LEÇON : l'app n'envoie que la question + agent_reference + conversation id.
Modèle, instructions et historique sont STOCKÉS CÔTÉ FOUNDRY → modifier l'agent dans
le portail change le comportement de toutes les apps, sans redéployer le code.

---

## 5. Configurer VS Code pour les agents
### Installation
Extensions (Ctrl+Maj+X) → "Foundry Toolkit" → Install → icône dans la barre d'activité.

### Connexion (procédure officielle = celle qui a marché pour moi)
Icône Azure → Azure Resources → Sign in → déplier l'abonnement → section Foundry
→ clic droit sur le projet → "Open in Foundry extension".
→ Le panneau Foundry Toolkit affiche agents, déploiements, connexions, vector stores.
(Avec un compte perso : choisir le bon annuaire via "Azure: Select Tenants".)

### Déployer un modèle depuis l'extension
Resources → Model deployments → "+" → modèle (ex. GPT-4.1) → nom du déploiement,
version, capacité (débit) → Deploy → il apparaît dans les listes des agents.

### Agents créés dans le portail ↔ VS Code
- Un agent créé dans le portail apparaît AUTOMATIQUEMENT dans l'extension.
- Les modifications faites dans VS Code peuvent être enregistrées dans Foundry
  → travail multi-plateforme sur le même agent.

### Gérer plusieurs agents (extension)
Parcourir par projet, basculer entre agents, COMPARER les configs (YAML côte à côte),
DUPLIQUER un agent (variantes), ARCHIVER les agents inutilisés.

### Ce que j'ai observé
- Colonne "Policy impact : Meets policy" sur les déploiements (conformité gouvernance).
- Section "Local Resources" : agents/modèles/outils créés localement avant déploiement.

---

## 6. Configurer et gérer un agent dans VS Code (concepteur + YAML)
- S'applique aux agents DÉCLARATIFS prompt-based
  (hosted = configurés par code ; workflow = autre schéma YAML, multi-agents).

### Propriétés (concepteur d'agent)
| Propriété | Rôle |
|---|---|
| Name | Identifie l'agent (listes, logs, équipe) |
| Model | Liste des déploiements EXISTANTS du projet |
| Description | Objectif lisible sans lire les instructions |
| Instructions | Comportement, personnalité, style |
| ID | Généré automatiquement, utilisé par les API |
| Temperature | 0.1-0.3 cohérent ; 0.7-1.0 créatif ; agents métier 0.3-0.7 |
| Top P | Défaut 1.0 ; plus bas = plus contraint |
→ Concepteur et YAML SYNCHRONISÉS.

### Structure du YAML d'un agent
```yaml
# yaml-language-server: $schema=https://aka.ms/ai-foundry-vsc/agent/1.0.0
version: 1.0.0
name: ...            # métadonnées : name, description, id, metadata (authors, tags)
model:
  id: 'gpt-4.1'      # déploiement
  options: {temperature: 0.5, top_p: 1}
instructions: |      # comportement
  ...
tools: []            # outils
```
Sections : métadonnées / modèle / instructions / outils. Validation YAML en temps réel.

### Avantages du YAML
Versionnage Git, modifications en masse, templates réutilisables, revue de code,
automatisation (génération par script).

### Bonnes pratiques
Versionner le YAML · noms et tags descriptifs · commenter les instructions complexes ·
TESTER après chaque modification · commencer simple puis itérer ·
UN agent = UN objectif clair (un agent qui fait tout est incohérent).

### Mon test
- travel-agent : temperature 0.3 + signature ajoutée dans VS Code, sauvegardée dans Foundry
  → 01_call_agent.py INCHANGÉ affiche la signature = config côté Foundry.
- YAML versionné : travel-agent.yaml

### Ce que montre l'Agent Builder (VS Code, version actuelle)
- L'écran s'appelle "Agent Builder" : Model (+ ⚙️ Temperature/Top P), Instructions
  (+ bouton Improve), Tools (toolbox), boutons Deploy / New Agent / View Code.
- Onglets : Playground · Conversations · Traces (débogage) · Evaluation.
- Agents VERSIONNÉS (v1, v2, v3…) : chaque Deploy crée une version → retour arrière possible.
- YAML : surtout pour les agents LOCAUX (Local Resources > Agents) ; agents distants
  modifiés via le Builder puis Deploy.
- Mon travel-agent a une toolbox avec web_search.

### Test : modification dans VS Code → effet sans toucher au code
- Ajout de "Signe chaque réponse par « — L'équipe Margie's Travel »" + temperature 0.3,
  Deploy → 01_call_agent.py INCHANGÉ affiche la signature ✅
- Anomalie : réponse 3 avec 2 signatures → probablement 2 messages dans la même
  réponse ; `output_text` CONCATÈNE tous les messages (vérifier response.output).

### Piège rencontré
- `ModuleNotFoundError: dotenv` → mauvais venv (.venv d'un autre projet) →
  `source ~/azureAi/venv/bin/activate`.

---

## 7. Étendre l'agent avec des outils — `02_agent_tools.py`
### Cycle d'appel d'outil (AUTOMATIQUE avec Agent Service)
Message → l'agent choisit les outils → les appelle avec des paramètres → résultats
→ réponse en langage naturel → utilisateur. Pas de code d'orchestration côté client
(≠ module outils du parcours 1 où MA boucle gérait function_call / function_call_output).

### Catalogue d'outils (Build > Tools ou VS Code)
| Catégorie | Exemples |
|---|---|
| Configuré (intégré) | Code interpreter, File search |
| Catalogue (registre) | Bing web search, Azure AI Search, SharePoint, serveurs MCP |
| Personnalisé | OpenAPI 3.0, implémentations personnalisées |

### Outils principaux
| Outil | Usage | À retenir |
|---|---|---|
| Code interpreter | Calculs, données, graphiques, fichiers | Python en bac à sable |
| File search | RAG sur documents CHARGÉS (PDF, docx, txt, md…) | Vector store, indexation auto |
| Bing web search | Infos actuelles | **Citations automatiques** ; YAML `bing_grounding` + `connection_id` |
| Azure AI Search | Index d'ENTREPRISE existants | ≠ file search (docs chargés vers l'agent) |
| OpenAPI | API externes (spec OpenAPI 3.0) | Foundry mappe paramètres et réponses |
| Autres | Navigateur, computer use, images, SharePoint, Fabric, deep research, A2A, mémoire | |

### Outils en YAML
`tools:` = liste ; certains outils demandent un `connection_id` (Bing) ou des
`vector_store_ids` (file search).

### Serveurs MCP (Model Context Protocol)
- Protocole standard pour exposer des outils réutilisables.
- Types : DISTANTS (prod, le plus courant), LOCAUX (dev/test), PERSONNALISÉS.
- Avantages : standard, réutilisable, outils communautaires, intégration simplifiée.

### Bonnes pratiques
- Outils INTÉGRÉS d'abord, personnalisés ensuite.
- N'ajouter que les outils nécessaires (chaque outil ajoute de la LATENCE).
- Dire dans les instructions QUAND utiliser (et ne pas utiliser) chaque outil.
- Tenir les documents à jour ; tester dans le playground (y compris les erreurs).
- **Toolbox** : regroupe des outils derrière UN point de terminaison MCP managé
  (auth centralisée, versions, gouvernance) ; mise à jour → tous les agents en
  profitent SANS redéploiement.

### Mon agent
travel-agent : toolbox (web_search) + code_interpreter + file_search (6 brochures,
vector store margies-brochures) + règles d'usage dans les instructions.

### Résultats observés — 02_agent_tools.py
| Question | Réponse | OK |
|---|---|---|
| Hôtels Margie's à Londres | Buckingham, City, Kensington (BROCHURES) | ✅ |
| Météo Dubaï | ~28 °C, nuageux, vent 13 km/h (actuel) | ✅ |
| 2400 € / 6 nuits, hôtel 310 € | 400 €/nuit, reste 540 € | ✅ |
- Tous les appels = `mcp_call` : les outils sont dans une TOOLBOX, exposée à l'agent
  comme UN serveur MCP managé ; file_search / web_search / code_interpreter
  s'exécutent DERRIÈRE ce point de terminaison (nom de l'outil dans `item.name`).
- AUCUNE boucle côté client : l'agent a choisi et appelé l'outil seul à chaque fois.
- Tokens in : 3202 (brochures injectées) > 1938 (web) > 1701 (calcul).

---

## 8. Tester, déployer et intégrer — `03_agent_endpoint.py`
### Stratégies de test (playground)
Chemin nominal · cas limites (ambigu, incomplet) · LIMITES (hors périmètre) ·
multi-tours (contexte) · appels d'outils (bon outil, bon moment) → consigner les résultats
(détecter les RÉGRESSIONS).

### Déployer dans le projet
- Portail : Enregistrer → confirmer version et déploiement.
- VS Code : "Save to Foundry" ; agents HÉBERGÉS : +Build > Deploy to Microsoft Foundry
  → **ZIP Code Deploy** (code source, sans image) ou **Conteneur BYOI** (image dans
  Azure Container Registry).

### Ce que reçoit CHAQUE agent (⭐ examen)
| Élément | Détail |
|---|---|
| Endpoint STABLE | URL inchangée entre les versions → les consommateurs ne sont pas perturbés |
| **Identité Entra PROPRE** | Son propre scope RBAC, DISTINCT de l'identité du projet |
| Authentification | Entra ID uniquement ; appelant = rôle **Foundry User** ; **PAS de clé API** |
- Endpoint : `https://<ressource>.services.ai.azure.com/api/projects/<projet>/agents/<agent>/endpoint/protocols/openai/responses`
- ⚠️ Les permissions de l'identité du projet NE SONT PAS transférées à l'agent :
  attribuer les rôles RBAC à l'identité de l'agent pour chaque ressource utilisée,
  sinon les outils qui marchaient en dev échouent en prod (erreurs d'autorisation).
- 403 Forbidden sur l'endpoint → l'appelant n'a pas le rôle Foundry User.
- Nouvelle version enregistrée → l'endpoint route automatiquement vers elle.
- Publication en une étape vers **Microsoft Teams** et **Microsoft 365 Copilot**.

### Intégration
- VS Code : agent > "View Code" → code d'auth, connexion, envoi, traitement des réponses.
- Modèles : app web, workflows pilotés par API, chatbots (session ↔ conversation),
  automatisation planifiée.

### Production
| Domaine | Mesures |
|---|---|
| Monitoring | **Application Insights** : temps de réponse, succès des outils, erreurs, tokens |
| Sécurité | Identités managées, moindre privilège, rétention des données |
| Coûts | Suivi des tokens, limite de longueur, limitation du débit |
| Erreurs | Retry avec **backoff exponentiel**, throttling progressif, valider les entrées |
| Conversations | Endpoint publié = Responses API **SANS ÉTAT** → l'historique est stocké CÔTÉ CLIENT |

### Résultat observé — 03_agent_endpoint.py
- Appel de l'endpoint stable .../agents/travel-agent/endpoint/protocols/openai/responses
  avec un jeton Entra ID (requests, sans SDK, sans clé) → HTTP 200 ✅ (droits suffisants).
- Q1 "Islande en mars" → réponse conforme aux instructions de l'agent.
- Q2 "Et pour les aurores boréales ?" → réponse GÉNÉRIQUE (Norvège, Laponie, Yukon…)
  → contexte PERDU = endpoint publié SANS ÉTAT : l'historique doit être géré par le client.
| | 01_call_agent.py | 03_agent_endpoint.py |
|---|---|---|
| Adresse | project endpoint + conversations | endpoint stable de l'agent |
| Contexte | conservé (conversation côté service) | perdu (sans état) |
