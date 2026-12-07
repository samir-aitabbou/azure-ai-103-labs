# Parcours 2 · Module 9 — Orchestrer une solution multi-agents avec Microsoft Agent Framework

**Objectifs :** construire des agents avec le SDK Agent Framework · savoir **quand utiliser quel pattern d'orchestration** · développer une solution multi-agents.
**5 patterns :** **Concurrent** · **Sequential** · **Group chat** · **Handoff** · **Magentic**
- Déjà vus (module 7, en visuel) : Sequential, Group chat ; nouveaux : Concurrent, Handoff, Magentic.
- Environnement : `~/azureAi/venv-af` (Agent Framework, module 8).

## 1. Introduction
- **Multi-agents** quand la tâche est **trop large pour un seul agent** → agents qui **collaborent dans la même conversation**.
- Scénario DevOps (4 agents spécialisés) : **Monitoring** (logs/métriques, détection d'anomalies, alertes) → **Root Cause Analysis** (corrèle anomalies ↔ changements récents) → **Automated Deployment** (CI/CD : correctif ou rollback) → **Reporting** (rapport + notification des parties prenantes).
- Bénéfices : **modulaire**, **évolutif**, moins d'interventions manuelles, communication et résolution rapides.
- Ce scénario = pipeline **séquentiel**.

## 2. Comprendre Agent Framework (nouveautés vs module 8)
- **Orchestration à interface unifiée** : tous les patterns se construisent et s'invoquent pareil → **changer de pattern sans réécrire la logique des agents**.
- **`BaseChatClient`** = abstraction commune des clients de chat (Azure OpenAI, OpenAI, Anthropic…) → indépendant du fournisseur.
- **`AgentSession`** = historique de conversation (ancien nom **`AgentThread`**).
- **Rôles des messages** : **USER · ASSISTANT · SYSTEM · TOOL** (résultat d'outil).
- Multi-agents + **human-in-the-loop** ; intègre des agents de plusieurs sources, dont **Foundry Agent Service**.
(Le reste — agents, outils, Code Interpreter / File Search / Web Search — voir notes du module 8.)

## 3. Comprendre l'orchestration des agents
**Pourquoi :** un agent seul = **un jeu d'instructions** → plusieurs agents permettent de **répartir** compétences / perspectives, **combiner** les sorties (meilleure décision), **enchaîner** les étapes, **router dynamiquement** le contrôle.

**Workflows Agent Framework** (= workflow ContosoPay, mais en code) :
| Composant | Rôle |
|---|---|
| **Executors** | « travailleurs » : reçoivent un message → agissent → produisent une sortie ; **agent IA OU logique personnalisée** |
| **Edges** | flux des messages entre executors (ordre et logique) |
| **Events** | observabilité / débogage |
| **Checkpointing** | **sauvegarder et reprendre** l'état d'un workflow |

**5 types d'edges :**
| Edge | Rôle | Exemple |
|---|---|---|
| **Direct** | A → B en séquence | saisie → réservation |
| **Conditional** | seulement si une condition est vraie | pas d'hôtel → autres dates |
| **Switch-Case** | routage selon des cas prédéfinis | VIP → premium, sinon standard |
| **Fan-Out** | **1 message → plusieurs** executors simultanément | vols + hôtels en parallèle |
| **Fan-In** | **plusieurs messages → 1** pour l'étape finale | résumé en un itinéraire |

**6 événements :** `WorkflowStartedEvent` (début) · `WorkflowOutputEvent` (sortie produite) · `WorkflowErrorEvent` (erreur) · `ExecutorInvokeEvent` (un executor démarre) · `ExecutorCompleteEvent` (un executor termine) · `RequestInfoEvent` (requête externe émise).

**5 patterns :**
| Pattern | Principe | Pour |
|---|---|---|
| **Concurrent** | même tâche à plusieurs agents **en parallèle**, résultats collectés indépendamment | analyses parallèles, sous-tâches indépendantes, **décision d'ensemble** |
| **Sequential** | sortie A → B → C, **ordre fixe** | pipelines, **raffinement progressif** |
| **Handoff** | **transfert dynamique** du contrôle, **un agent actif à la fois** | **escalade**, repli, **routage vers un expert** |
| **Group chat** | conversation partagée, un **chat manager choisit qui parle** (humain possible) | **brainstorming**, résolution collaborative, **consensus** |
| **Magentic** | un **manager planifie, délègue, s'adapte** | problèmes **ouverts, complexes**, chemin qui évolue |

**Déroulé unifié :** 1) définir les agents → 2) choisir / créer le pattern (+ manager si besoin) → 3) callbacks / transformations (option) → 4) démarrer le **runtime** → 5) **invoquer** avec la tâche → 6) résultats **asynchrones**. Même interface → on change de pattern **sans réécrire les agents**.

Questions types : « Envoyer une demande à plusieurs agents en même temps » → **Fan-Out** / **Concurrent** · « Combiner les résultats en une réponse » → **Fan-In** · « Router les VIP différemment » → **Switch-Case** · « Reprendre un workflow interrompu » → **checkpointing** · « Un seul agent actif, transfert vers un spécialiste » → **Handoff** · « Problème ouvert, plan qui évolue » → **Magentic** · « Savoir quand un executor a fini » → **ExecutorCompleteEvent**.

## 3. Comprendre l'orchestration des agents
**Pourquoi :** un agent seul = **un jeu d'instructions** → plusieurs agents permettent de **répartir** compétences / perspectives, **combiner** les sorties (meilleure décision), **enchaîner** les étapes, **router dynamiquement** le contrôle.

**Workflows Agent Framework** (= workflow ContosoPay, mais en code) :
| Composant | Rôle |
|---|---|
| **Executors** | « travailleurs » : reçoivent un message → agissent → produisent une sortie ; **agent IA OU logique personnalisée** |
| **Edges** | flux des messages entre executors (ordre et logique) |
| **Events** | observabilité / débogage |
| **Checkpointing** | **sauvegarder et reprendre** l'état d'un workflow |

**5 types d'edges :**
| Edge | Rôle | Exemple |
|---|---|---|
| **Direct** | A → B en séquence | saisie → réservation |
| **Conditional** | seulement si une condition est vraie | pas d'hôtel → autres dates |
| **Switch-Case** | routage selon des cas prédéfinis | VIP → premium, sinon standard |
| **Fan-Out** | **1 message → plusieurs** executors simultanément | vols + hôtels en parallèle |
| **Fan-In** | **plusieurs messages → 1** pour l'étape finale | résumé en un itinéraire |

**6 événements :** `WorkflowStartedEvent` (début) · `WorkflowOutputEvent` (sortie produite) · `WorkflowErrorEvent` (erreur) · `ExecutorInvokeEvent` (un executor démarre) · `ExecutorCompleteEvent` (un executor termine) · `RequestInfoEvent` (requête externe émise).

**5 patterns :**
| Pattern | Principe | Pour |
|---|---|---|
| **Concurrent** | même tâche à plusieurs agents **en parallèle**, résultats collectés indépendamment | analyses parallèles, sous-tâches indépendantes, **décision d'ensemble** |
| **Sequential** | sortie A → B → C, **ordre fixe** | pipelines, **raffinement progressif** |
| **Handoff** | **transfert dynamique** du contrôle, **un agent actif à la fois** | **escalade**, repli, **routage vers un expert** |
| **Group chat** | conversation partagée, un **chat manager choisit qui parle** (humain possible) | **brainstorming**, résolution collaborative, **consensus** |
| **Magentic** | un **manager planifie, délègue, s'adapte** | problèmes **ouverts, complexes**, chemin qui évolue |

**Déroulé unifié :** 1) définir les agents → 2) choisir / créer le pattern (+ manager si besoin) → 3) callbacks / transformations (option) → 4) démarrer le **runtime** → 5) **invoquer** avec la tâche → 6) résultats **asynchrones**. Même interface → on change de pattern **sans réécrire les agents**.

Questions types : « Envoyer une demande à plusieurs agents en même temps » → **Fan-Out** / **Concurrent** · « Combiner les résultats en une réponse » → **Fan-In** · « Router les VIP différemment » → **Switch-Case** · « Reprendre un workflow interrompu » → **checkpointing** · « Un seul agent actif, transfert vers un spécialiste » → **Handoff** · « Problème ouvert, plan qui évolue » → **Magentic** · « Savoir quand un executor a fini » → **ExecutorCompleteEvent**.

## 4. Orchestration concurrente
- **Même tâche → plusieurs agents en parallèle**, chacun **indépendant** (ne voit pas les autres) → **collecteur** qui agrège (= **Fan-Out + Fan-In**). Agrégation **facultative** (chaque agent peut produire son propre résultat : outil, base de données…). Agents fixes ou **choisis dynamiquement** selon la tâche.
| ✅ Utiliser | ❌ Éviter |
|---|---|
| sous-tâches **indépendantes** | agents qui doivent **s'appuyer sur le travail des autres** / ordre précis |
| angles **variés** (technique, métier, créatif) | **séquence stricte** ou résultats **reproductibles** exigés |
| **brainstorming**, **ensemble reasoning**, **vote / quorum** | **quotas** (TPM) rendant le parallèle inefficace (cf. 429 vécu au module 4) |
| **vitesse** (moins d'attente) | modifications **concurrentes de données partagées** |
| | pas de moyen de **résoudre les contradictions** |
| | **agrégation** trop complexe ou qui dégrade la qualité |

**Implémentation :** chat client (ex. `AzureOpenAIChatClient`) → agents via `client.create_agent(name, instructions)` → **`ConcurrentBuilder().participants([...]).build()`** → `workflow.run(tâche)` → **`get_outputs()`** → messages agrégés avec **nom de l'auteur + contenu**.

Questions types : « 3 experts donnent chacun leur avis sur la même proposition » → **Concurrent** · « Classe pour exécuter des agents en parallèle » → **`ConcurrentBuilder`** · « L'agent B a besoin du résultat de A » → **pas Concurrent** (→ Sequential).

## 5. Orchestration séquentielle
- **Sortie d'un agent = entrée du suivant**, **ordre fixe** (ex. Summarizer → Translator → QA) = **Direct edges**.
| ✅ Utiliser | ❌ Éviter |
|---|---|
| étapes **ordonnées** et **dépendantes** | étapes **indépendantes / parallélisables** (→ Concurrent) |
| pipelines de données (chaque étape ajoute ce dont la suivante a besoin) | **un seul agent** suffit |
| étapes impossibles en parallèle | étape amont pouvant **échouer** sans moyen d'**arrêter / corriger** la suite (**propagation d'erreurs**) |
| **raffinement progressif** (brouillon → relecture → finition) | **collaboration dynamique** (→ Group chat) |
| comportement des agents connu, retards / échecs gérables | **itérations, retours en arrière, routage dynamique** (→ Handoff / Magentic) |
⚠️ Risque : **propagation des erreurs** → prévoir des garde-fous (cf. `confidence > 0.6` dans ContosoPay).

**Implémentation :** chat client → `create_agent` → **`SequentialBuilder().participants([...]).build()`** (ordre de la liste = ordre d'exécution) → **`run_stream(tâche)`** → boucle async → filtrer les **`WorkflowOutputEvent`** → **conversation finale complète** (contribution de chaque agent).
| | Concurrent | Sequential |
|---|---|---|
| Builder | `ConcurrentBuilder` | `SequentialBuilder` |
| Exécution | `run()` → `get_outputs()` | `run_stream()` → `WorkflowOutputEvent` |
| Résultat | réponses de tous (parallèle) | conversation enrichie étape par étape |

Questions types : « Rédiger → relire → traduire un document » → **Sequential** · « Événement contenant les résultats du pipeline » → **`WorkflowOutputEvent`** · « Les étapes peuvent tourner en même temps » → pas Sequential (→ **Concurrent**).

## 6. Orchestration group chat
- Conversation **partagée** entre agents (+ **humain** optionnel), pilotée par un **chat manager central** qui choisit **qui parle ensuite** et **quand demander l'humain**. Agents = contributeurs à la discussion (ne modifient généralement pas les systèmes).
- **Maker-checker** : un agent **propose**, un autre **critique** → feedback → nouvelle proposition… jusqu'à satisfaction (tour par tour, géré par le manager) = workflow **élève ⇄ professeur** du module 7.
| ✅ Utiliser | ❌ Éviter |
|---|---|
| collaboration libre ou guidée (humains possibles) | délégation simple / pipeline linéaire |
| boucles **maker-checker** | **vitesse temps réel** (coût de la discussion) |
| **supervision humaine** en direct | workflow **hiérarchique / déterministe** sans discussion |
| conversation **transparente et auditable** (un seul fil) | manager incapable de savoir **quand c'est fini** |
| brainstorming, débat / consensus, contrôle qualité multi-experts | **trop d'agents** → ⭐ **limiter à 3 maximum** |

**Implémentation :** `GroupChatBuilder().participants([...]).build()` → `run()` → `get_outputs()` (messages avec auteur).
⚠️ L'unité dit « en parallèle / concurrently » = **erreur de copier-coller** : le group chat est **tour par tour**, le parallèle = **Concurrent**.

**Manager personnalisé** : hériter de **`GroupChatManager`** → contrôler filtrage / résumé, choix du prochain agent, demande d'entrée humaine, fin de conversation.
⭐ **Ordre des appels à chaque tour :**
1. **`should_request_user_input`** — faut-il l'humain avant le prochain agent ?
2. **`should_terminate`** — faut-il arrêter (ex. nombre max de tours) ?
3. **`filter_results`** — si fin : résumer / traiter la conversation finale
4. **`select_next_agent`** — si on continue : choisir qui parle
→ entrée humaine et terminaison vérifiées **avant** d'avancer.

Questions types : « Un rédacteur et un relecteur itèrent jusqu'à validation » → **Group chat (maker-checker)** · « Première méthode appelée à chaque tour » → **`should_request_user_input`** · « Méthode qui choisit le prochain intervenant » → **`select_next_agent`** · « Nombre d'agents recommandé » → **3 ou moins** · « Classe à étendre pour personnaliser » → **`GroupChatManager`**.

## 7. Orchestration handoff
- Un agent **transfère complètement le contrôle** à l'agent le plus compétent selon le **contexte** ou la demande → **un seul agent actif à la fois** (ex. General Support → Technical Expert / Billing ; chaque agent peut terminer ou solliciter l'humain).
- = **workflow ContosoPay** (triage → facturation vers humain / technique et général vers Resolution-Agent), mais en code.
| | Handoff | Group chat |
|---|---|---|
| Décision | **sortie de l'agent courant** (classification) | **manager central** |
| Agents actifs | **un seul**, transfert complet | tous participent, à tour de rôle |
| Pour | routage vers expert, escalade | débat, maker-checker, consensus |
| ✅ Utiliser | ❌ Éviter |
|---|---|
| bon agent **inconnu à l'avance** | agents et ordre **connus et fixes** |
| expertise qui **émerge en cours de traitement** | routage **simple par règles** |
| problèmes **multi-domaines**, un spécialiste à la fois | **mauvais routage** frustrant pour l'utilisateur |
| **signaux clairs** de quand / à qui transférer | opérations **simultanées** (→ Concurrent) |
| | risque de **boucles infinies / ping-pong** entre agents |

**Implémentation = workflow de contrôle + edges switch-case :**
1. **Modèles Pydantic** + **`response_format`** → classification en **JSON structuré** ; data classes pour passer l'info entre étapes
2. **Executors** : stockage de l'entrée (**état partagé**) → agent classifieur ; **transformation** (JSON → objet de routage typé) ; **un handler par résultat** (conditions de garde)
3. **Routage** : fonctions-fabriques de **conditions** → objets **`Case`** dans un **switch-case edge group** ; ⭐ **toujours un cas `Default`** (repli)
4. **`WorkflowBuilder`** : edges normaux + switch-case ; **premier cas qui correspond**, sinon Default ; **executor terminal** qui produit la sortie

Questions types : « Le spécialiste nécessaire n'apparaît qu'en cours de conversation » → **Handoff** · « Garantir un traitement si aucune catégorie ne correspond » → **cas `Default`** · « Classe pour assembler executors et edges » → **`WorkflowBuilder`** · « Risque spécifique » → **boucles de transfert infinies**.

## 8. Orchestration Magentic
- **Manager Magentic** (orchestrateur) qui coordonne des agents spécialisés pour des tâches **complexes et ouvertes** : choisit qui agit selon le contexte, la progression et les capacités ; maintient un **contexte partagé** ; **adapte le plan en temps réel**. La **démarche documentée** compte autant que la solution.

**2 boucles / 2 registres :**
- **Task Ledger** (boucle externe = planifier) : faits **donnés / vérifiés**, faits **à rechercher**, faits **à déduire** (calcul, logique), **hypothèses éclairées**, **plan**.
- **Progress Ledger** (boucle interne = exécuter) : tâche terminée ? boucles improductives ? progrès en cours ? **prochain intervenant** ? **instruction** à lui donner ?
- Terminé → réponse finale (ou meilleure hypothèse) ; progrès → l'agent agit → retour au Progress Ledger ; pas de progrès → **stall count > 2 → REPLANIFIER** (retour au Task Ledger).
- Les agents **observent et agissent selon les instructions** de l'orchestrateur.

| ✅ Utiliser | ❌ Éviter |
|---|---|
| problème **complexe / ouvert**, **sans chemin prédéfini** | chemin **fixe / déterministe** |
| avis de **plusieurs spécialistes** nécessaire | pas besoin de **registre / plan** |
| **plan documenté** pour une **revue humaine** | tâche simple (pattern plus léger) |
| agents avec **outils agissant sur des systèmes externes** | **vitesse prioritaire** (Magentic privilégie la planification) |
| plan d'exécution **construit pas à pas** utile | risque de **blocages / boucles** sans issue |

**Implémentation :** agents spécialisés (`ChatAgent`) → **callback async** (messages de l'orchestrateur, streaming des agents, résultat final) → **`MagenticBuilder`** (participants + callback streaming + **standard manager**) → paramètres du manager : **max round count**, **stall count**, **reset count** → **`run_stream(tâche)`** → **`WorkflowOutputEvent`** = résultat final.

## Récapitulatif des 5 patterns
| Pattern | En une phrase | Builder |
|---|---|---|
| **Concurrent** | même tâche à tous **en parallèle** → agrégation | `ConcurrentBuilder` |
| **Sequential** | **pipeline fixe** A → B → C | `SequentialBuilder` |
| **Group chat** | **discussion** pilotée par un **chat manager** (maker-checker) | `GroupChatBuilder` |
| **Handoff** | **transfert** vers l'expert, **un seul actif** (switch-case) | `WorkflowBuilder` + switch-case |
| **Magentic** | un **manager planifie, délègue, replanifie** (Task / Progress Ledger) | `MagenticBuilder` |

Questions types : « Tâche ouverte, plan inconnu, plan à faire valider par un humain » → **Magentic** · « Que se passe-t-il si l'équipe piétine ? » → **stall count dépassé → replanification** · « Registre contenant faits et plan » → **Task Ledger** ; « qui parle ensuite » → **Progress Ledger** · « Paramètres du standard manager » → **max rounds, stall count, reset count**.

## Exercice — pipeline séquentiel de feedback client ✅ 29/11
**Dossier :** `exercise/agents.py` · venv `venv-af` + **`agent-framework-orchestrations==1.0.1`** · `.env` : `AZURE_AI_PROJECT_ENDPOINT`, `AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-4.1-mini` · aucune ressource Azure créée.
**Lancer :** `python agents.py` (feedback par défaut) ou `python agents.py "autre feedback"`

**Code clé :**
```python
from agent_framework.orchestrations import SequentialBuilder
chat_client = FoundryChatClient(credential=AzureCliCredential(), project_endpoint=..., model=...)
summarizer = chat_client.as_agent(name="summarizer", instructions=...)   # + classifier, action
workflow = SequentialBuilder(participants=[summarizer, classifier, action], output_from="all").build()
result = await workflow.run(f"Customer feedback: {feedback}")
for response in result.get_outputs(): for msg in response.messages: print(msg.author_name, msg.text)
```
**Résultats :**
| Feedback | summarizer | classifier | action |
|---|---|---|---|
| mode sombre | demande de dark mode pour usage nocturne | **Feature request** | backlog produit |
| support client | support rapide, poli, efficace | **Positive** | partager avec l'équipe support |

**Leçons :**
- Ordre de `participants` = ordre d'exécution ; chaque agent reçoit la **conversation enrichie** par les précédents → **raffinement progressif** (l'agent action adapte sa réponse au résumé).
- `output_from="all"` → sortie de **chaque** agent (sinon seulement la finale).
- `chat_client.as_agent(...)` crée un agent **éphémère** (rien dans Foundry à nettoyer).
- Séquentiel = **un appel au modèle à la fois** → pas de risque 429 lié au parallélisme.
- ⚠️ classifier en **texte libre** → pour router dessus (handoff), utiliser une **sortie structurée** (enum), comme le JSON Schema de Triage-Agent.
