# Parcours 2 · Module 7 — Créer des workflows pilotés par des agents (Microsoft Foundry)

**Objectifs :** nœuds, variables et sorties d'agents qui contrôlent l'exécution · **routage** par **sorties structurées** + logique conditionnelle · boucle **For-Each** sur plusieurs entrées · **human-in-the-loop** et **escalade** pour les éléments à faible confiance · expressions **Power Fx** pour manipuler les données et le flux.
**Unités :** intro · comprendre les workflows · patterns de workflow · créer dans Foundry · ajouter des agents · Power Fx · maintenir · utiliser en code · exercice · évaluation.
Rappel module 1 : 3 types d'agents Foundry = **prompt** (déclaratif) · **workflow** (YAML) · **hosted** (conteneur).

## 1. Introduction
- **Workflows d'agents** = orchestrer **plusieurs agents** + **contrôle de flux** + **garde-fous à l'exécution**.
- **Éditeur visuel (canvas)** dans Foundry, peu de code : définir quand les agents sont appelés, comment les données circulent entre les étapes, quelles décisions prendre selon les sorties des agents ; **observer le chemin d'exécution** et **inspecter les résultats intermédiaires**.
- Scénario : support client SaaS (litiges de facturation, erreurs d'API, questions pratiques) → tout à la main ne passe pas à l'échelle, tout automatiser n'est pas sûr → **agents + logique conditionnelle + escalade human-in-the-loop** = triage à l'échelle, fiable et contrôlé.

## 2. Comprendre les workflows
- Approche **visuelle et déclarative** : on décrit **quoi faire et quand** → la **plateforme gère l'exécution et l'état**. Idéal pour les processus métier mêlant raisonnement IA, logique et interaction utilisateur.
- Workflow = **nœuds connectés** ; chaque nœud a une fonction (appeler un agent, évaluer une condition, gérer des données, communiquer avec l'utilisateur) → ils forment le **chemin d'exécution**.
- Atout : **coordonner plusieurs agents** aux responsabilités distinctes (**classification → décision → résolution**) → plus robuste qu'un agent unique sur des tâches complexes ou ambiguës.
- **Automatisation + supervision** : si la confiance est faible ou le contexte insuffisant → **pause**, **demande d'avis humain**, **escalade**.

**Exemple (schéma « group chat » élève/professeur) :**
`Start → Set variable → student-agent → teacher-agent → Set variable (TurnCount+1) → If/Else`
- **If** `!IsBlank(Find("[COMPLETE]", Upper(Last(Local.LatestMessage).Text)))` → **End** (mot-clé de fin dans le dernier message)
- **Else If** `Local.TurnCount >= 4` → **Send message** (limite de tours)
- **Else** → **Go to** student-agent (boucle)
→ variables `Local.*` · expressions **Power Fx** (IsBlank, Find, Upper, Last) · boucle **Go to** · ⚠️ **double condition d'arrêt** (mot-clé **ou** nombre max de tours) pour éviter une boucle infinie et des coûts en tokens.

## 3. Patterns de workflow (3 prédéfinis dans Foundry)
| Pattern | Fonctionnement | Idéal pour |
|---|---|---|
| **Sequential** | chemin **fixe** pas à pas ; la sortie de chaque nœud alimente le suivant | **pipelines multi-étapes** (valider → enrichir → générer) ; prévisible, bon point de départ |
| **Human-in-the-loop** | **pause** : pose une question → **attend** la réponse → reprend selon l'entrée | **approbations**, confirmations, **contexte manquant** à fournir par une personne |
| **Group chat** | le contrôle **passe d'un agent à l'autre** selon le contexte, des règles ou des résultats intermédiaires | **plusieurs agents spécialisés** qui collaborent (support client, questions multi-domaines) ; interactions flexibles |
→ Choisir le pattern **avant** de concevoir le workflow.

Questions types : « Pipeline fixe validation → enrichissement → réponse » → **Sequential** · « Validation d'un manager avant remboursement » → **Human-in-the-loop** · « Agents facturation, technique et commercial qui se passent la main selon la demande » → **Group chat**.

## 4. Créer des workflows dans Microsoft Foundry
- **Designer visuel** : nœuds connectés ; les **connexions** définissent l'ordre d'exécution. Départ : **canvas vide** ou **pattern prédéfini** (ex. Sequential).
- ⚠️ **Pas de sauvegarde automatique** → sauvegarder régulièrement (chaque sauvegarde = une version).
- Vues : **Visualizer** (canvas) · **YAML** (définition déclarative) · **Code**.

**Types de nœuds (menu « Add a workflow action ») :**
| Catégorie | Nœuds | Rôle |
|---|---|---|
| **Invoke** | **Invoke agent** | appelle un agent du projet (ou en crée un) ; sortie **texte libre ou structurée (JSON)** réutilisable → classification, raisonnement, recommandations |
| **Flow** | **If/Else** · **Go To** · **For Each** | branchement conditionnel · saut vers un autre nœud · **boucle sur une liste** |
| **Data transformation** | **Set variable** · **Reset variable** · **Parse value** | affecter / réinitialiser une variable · **extraire** une donnée d'une sortie structurée ou **convertir** un format |
| **Basic chat** | Send message · Ask question | envoyer un message / **demander une saisie** à l'utilisateur (souvent stockée dans une variable) |
| **End** | End | fin du workflow (résultat ou statut final optionnel) |

- **Variables** = **état partagé** entre nœuds (sortie d'agent, saisie utilisateur → décisions suivantes).
- Exécution **dans un contexte conversationnel** → test via la fenêtre de chat ; suivre le chemin d'exécution, valider chaque étape avant d'ajouter de la complexité.

Questions types : « Traiter chaque élément d'une liste de tickets » → **For Each** · « Extraire le champ `category` du JSON de l'agent » → **Parse value** · « Revenir à un nœud précédent » → **Go To** · « Collecter une info auprès de l'utilisateur » → **Basic chat (Ask question)** + variable.

## 5. Ajouter des agents à un workflow
- Nœud **Invoke agent** : agent **existant** du projet ou **créé dans le designer** ; on y configure **outils, bases de connaissances, mémoire, guardrails**.
- Le workflow **passe le contexte** (saisie utilisateur, variables) → récupère la réponse pour les étapes suivantes.
- **Réutilisation** des agents entre workflows → **conception modulaire** (un agent de catégorisation partagé + des agents de résolution distincts) = séparation des responsabilités.

**Onglet Details → Parameters :** Temperature, Top P, **Text format** :
| Format | Résultat | Usage |
|---|---|---|
| **Text** | texte libre | réponse destinée à l'utilisateur |
| **JSON Object** | JSON valide, **sans structure imposée** | peu fiable pour du routage |
| **JSON Schema** | JSON **conforme à un schéma** (champs, types, `enum`) | ⭐ quand la sortie **pilote le flux** (routage, conditions, variables) |
→ même principe que `strict=True` + JSON Schema des FunctionTool (module 2) ; un `enum` de catégories rend le routage fiable.

**Onglet Action settings :**
| Réglage | Exemple | Rôle |
|---|---|---|
| **Input message** | `System.LastMessage` | message envoyé à l'agent |
| **Automatically include agent response…** | activé / désactivé | réponse **affichée dans la conversation** du workflow, ou **interne** (ex. agent de classification) |
| **Save agent output message as** | `Local.TextOutput` | stocke la **réponse texte** |
| **Save output json_object/json_schema as** | `Local.JsonOutput` | stocke la **sortie structurée** (→ `Local.JsonOutput.category`) |
- **Portées de variables :** `System.*` (fournies par la plateforme : dernier message, conversation…) · `Local.*` (créées dans le workflow).

Questions types : « Garantir que la sortie de l'agent contient un champ `category` parmi 3 valeurs » → **JSON Schema** (+ enum) · « Où indiquer la variable qui reçoit la sortie de l'agent ? » → **Action settings** · « Classer sans afficher la réponse à l'utilisateur » → désactiver **Automatically include agent response**.

## 6. Power Fx dans les workflows
- **Power Fx** = langage **low-code de type Excel**, « colle » du workflow : utilisé là où l'on **décide** (If/Else), **affecte** des variables (Set variable) ou **boucle** (For Each).
- Formule = **expression qui renvoie une valeur** ; référence les variables **`System.*`** (contexte : activité courante, dernier message, infos utilisateur) et **`Local.*`** (données créées pendant l'exécution).
- **Conditions** dans les nœuds If/Else (variables, **sorties structurées d'agents**…) ; **For Each** itère sur une collection → traiter plusieurs tickets **sans dupliquer** les nœuds.

| Usage | Formule |
|---|---|
| majuscules / minuscules | `Upper(Local.Input)` / `Lower(Local.Input)` |
| longueur | `Len(Local.Input)` |
| condition (true/false) | `Local.Confidence > 0.8` |
| choisir une valeur | `If(Local.Confidence > 0.8, "Proceed", "Escalate")` |
| somme d'une liste | `Sum([10, 20, 30])` |
| somme d'une colonne | `Sum(Local.ItemList, Amount)` |
| nombre d'éléments | `Count(Local.ItemList)` |
| valeur vide ? | `IsBlank(Local.Input)` |
| table sans lignes ? | `IsEmpty(Local.ItemList)` |
| appliquer à chaque élément | `ForAll(Local.ItemList, Upper(Name))` |
| concaténer | `Concatenate(Local.FirstName, " ", Local.LastName)` |

⚠️ **`IsBlank`** = valeur vide (texte / variable) ≠ **`IsEmpty`** = **table** sans enregistrement.
⚠️ Fonction **`If()`** = renvoie une **valeur** ≠ **nœud If/Else** = **aiguille l'exécution**.

**Pattern escalade :** agent en JSON Schema `{category, confidence}` → `Local.JsonOutput` → If/Else `Local.JsonOutput.confidence > 0.8` → traitement auto, sinon **human-in-the-loop / escalade**.

Questions types : « Escalader si la confiance < 0.8 » → If/Else avec `Local.Confidence > 0.8` · « Vérifier qu'une liste de tickets n'est pas vide » → **`IsEmpty`** · « Total des montants d'une table » → **`Sum(Local.ItemList, Amount)`**.

## 7. Maintenir les workflows
**Deux représentations synchronisées** (une modif dans l'une se reflète dans l'autre) :
| Vue | Usage |
|---|---|
| **Visual canvas** | compréhension, **traçage des chemins d'exécution**, collaboration |
| **YAML** | configuration avancée, **suivi de versions**, intégration au **contrôle de source** (git) |

- **Versionnement** : chaque sauvegarde → **nouvelle version immuable** → consulter, **comparer**, **revenir en arrière** (rollback) ; traçabilité (qui a changé quoi et pourquoi). Même principe que les versions d'agents.
- **Notes** dans le visualiseur : attachées à des nœuds ou sections → expliquer les choix de conception, l'usage des variables (ex. « Triage-Agent classe en technical / billing / general ; sortie dans `Local.TicketCategory` avec score de confiance »).

**Bonnes pratiques :** retirer les nœuds **inutilisés ou redondants** · traiter les **sorties structurées** de façon **cohérente** · **documenter** avec des notes · s'appuyer sur l'**historique des versions** pour valider les mises à jour.

Questions types : « Mettre le workflow sous git / revue de code » → **YAML** · « Une modif casse le workflow » → **revenir à une version précédente** (versions immuables) · « Expliquer une variable aux futurs mainteneurs » → **notes** dans le visualiseur.

## 8. Utiliser les workflows dans le code
- Conçu dans le portail (designer → **YAML** généré) ; enregistré dans le projet → **appelé par son nom** via l'**Azure AI Projects SDK** ; le YAML peut être **téléchargé** et versionné dans le dépôt.
- ⭐ **Un workflow s'appelle comme un agent** (c'est un *workflow agent*) : `AIProjectClient` → `get_openai_client()` → `conversations.create()` → `responses.create(conversation=…, extra_body={"agent_reference": {"name": "triage-workflow", "type": "agent_reference"}}, input="…", stream=True)`
  (le cours écrit `{"agent": {...}}` = **syntaxe dépréciée** ; reconnaître les deux)
- **`input`** : question utilisateur · description de ticket à classer · données à traiter · **chaîne vide** (démarre le workflow sans entrée).

**Événements (streaming) :**
| Événement | Signification |
|---|---|
| `response.completed` | workflow **terminé** → réponse finale dans `event.response.output` (`output_text`) |
| `response.output_item.done` avec `item.type == ItemType.WORKFLOW_ACTION` | une **action / un nœud** terminé → `item.action_id`, `item.status` |
- Sans streaming : attendre la fin et lire la réponse finale.
- **Human-in-the-loop** : le workflow se met en **pause** → **envoyer un nouveau message dans la même conversation** pour fournir la saisie et **reprendre**.

**Scénarios :** applications web · **API / microservices** (REST) · **traitement par lots** · **tests automatisés en CI/CD** · interfaces sur mesure.

Questions types : « Suivre l'avancement nœud par nœud » → `response.output_item.done` + `WORKFLOW_ACTION` · « Reprendre un workflow en attente d'approbation » → **nouveau message dans la même conversation** · « Démarrer un workflow sans entrée » → `input=""`.

## Exercice — Workflow ContosoPay (portail) ✅ 28/11
Workflow `ContosoPay-Customer-Support-Triage` (projet ai103-chat-app, gpt-4.1-mini) — **version 5**.
Agents : **Triage-Agent** (sortie **JSON Schema** `category_response` : customer_issue / category / confidence, strict) + **Resolution-Agent** (texte).

**Structure :** Set variable `Local.SupportTickets` (3 tickets) → **For each** (`Local.CurrentTicket`) → Triage-Agent (`input = Local.CurrentTicket`, sorties `Local.TriageOutputText` / `Local.TriageOutputJson`) → If `confidence > 0.6` → If `category = "Billing"` → message d'escalade ; Else → Resolution-Agent (`input = Local.TriageOutputText`) ; Else (confiance faible) → message « low confidence… {Local.CurrentTicket} ».

**Problème rencontré :** les If/Else créés sur le canvas n'étaient pas dans la boucle / pas rattachés (absents du YAML) → **corrigé en réécrivant le YAML** (synchronisé avec le canvas).

**YAML à connaître :**
| YAML | Sens |
|---|---|
| `trigger: kind: OnConversationStart` | démarre à l'ouverture de la conversation |
| `SetVariable` + `value: =[...]` | `=` → **formule Power Fx** |
| `Foreach` : `items` / `value` / `index` | liste · élément courant · compteur |
| `InvokeAzureAgent` : `input.messages`, `output.messages` / `output.responseObject`, `autoSend`, `conversationId: =System.ConversationId` | appel d'agent, sortie texte / JSON, affichage dans la conversation, conversation partagée |
| `ConditionGroup` : `conditions` (condition + actions) / `elseActions` | If / Else If / Else |
| `SendActivity` : `activity` (`{Local.Var}` = interpolation) | Send message |
- Power Fx : égalité = **`=`** (pas `==`).

**Résultat (Preview) :**
| Ticket | Catégorie | Confiance | Chemin |
|---|---|---|---|
| API 403 | Technical | 0,95 | Resolution-Agent (dépannage, sans demander de secrets) |
| Export CSV | **General** (règle anti-ambiguïté OK) | 0,90 | Resolution-Agent |
| Double facturation | Billing | 0,95 | **escalade humaine** |

⚠️ **Leçon :** pour le ticket CSV, Resolution-Agent **invente l'interface** (« Invoices → Export CSV ») → **réponse non ancrée** (pas de base de connaissances). Le workflow orchestre, mais **chaque agent doit être ancré** (Foundry IQ) et avoir une consigne « dire si l'info est absente ».

## Exercice — appel du workflow en code ✅ 28/11
`exercise/workflow.py` (venv-agents) : `conversations.create()` → `responses.create(conversation, agent_reference=<nom du workflow>, input="Start", stream=True)` → événements → `responses.retrieve(id).output_text` → suppression de la **conversation** uniquement (le workflow et les agents restent).
**Événements observés** (`response.output_item.done`, `item.type == "workflow_action"`) = **id des nœuds du YAML** :
set_tickets → [triage_agent → resolution_agent] ×2 → [triage_agent → escalate_billing] + loop_tickets
- Les `ConditionGroup` n'émettent pas d'action « completed » → la branche suivie se déduit du nœud suivant.
- ⚠️ `output_text` (préversion) : JSON du triage **répété** (Billing ~20×) alors que triage_agent n'a tourné que 3 fois → **artefact d'agrégation de la sortie**, pas des appels en double. En pratique : lire les événements par action / les variables, et dédupliquer.
- Un workflow **s'appelle exactement comme un agent** (`agent_reference`) : c'est un *workflow agent*.
