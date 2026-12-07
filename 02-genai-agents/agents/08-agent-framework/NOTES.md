# Parcours 2 · Module 8 — Développer un agent avec Microsoft Agent Framework

**Objectifs :** se connecter à un projet Foundry avec Agent Framework · créer des agents **Foundry Agent Service** avec le SDK Agent Framework · intégrer des **fonctions (plugins / outils)** à l'agent.
**Agent Framework** = **SDK open source** (Python / .NET) pour écrire des agents **en code** ; **successeur de Semantic Kernel + AutoGen**.

**Différence avec les modules précédents :**
| Foundry Agent Service direct (modules 1–7) | Agent Framework |
|---|---|
| `AIProjectClient` + `get_openai_client()` | client du framework (ex. `AzureAIAgentClient`) |
| `create_version(PromptAgentDefinition(...))` | `create_agent(instructions, tools=[...])` |
| `FunctionTool` + **JSON Schema écrit à la main** | **simple fonction Python** (annotations de type + docstring) |
| boucle `function_call` → `function_call_output` **codée à la main** | le framework **exécute les fonctions automatiquement** |

## 1. Introduction
- **Agent Framework = nouvelle génération de Semantic Kernel ET d'AutoGen** (mêmes équipes) :
| Hérité d'AutoGen | Hérité de Semantic Kernel | Nouveau |
|---|---|---|
| abstractions d'agents **simples** | **état par session**, **typage fort**, **middleware**, **télémétrie** | **workflows en graphe** → **orchestration multi-agents explicite** |
- SDK **prêt pour la production**, pour un agent seul ou plusieurs agents.
- Module : Agent Framework + **Foundry Agent Service**.
- Scénario : agent qui **extrait** les données de notes de frais → **met en forme** → **envoie par e-mail** (outils + gestion de session).

Question type : « Successeur de Semantic Kernel et d'AutoGen » → **Microsoft Agent Framework**.

## 2. Comprendre les agents d'Agent Framework
- Tous les agents dérivent d'une **classe de base `Agent` unique** → même interface quel que soit le fournisseur de modèle.
- Briques **composables** (au lieu d'assembler soi-même mémoire + outils + accès modèle) :
| Brique | Rôle |
|---|---|
| **Model clients** | interface unique vers plusieurs fournisseurs d'IA |
| **Agent session** | état de conversation persistant sur plusieurs tours |
| **Context providers** | **mémoire** plug-and-play qui injecte dynamiquement des infos pertinentes |
| **Function tools** | fonctions **enregistrées automatiquement**, **schéma généré par le framework** |
| **MCP clients** | support MCP intégré → **découverte d'outils à l'exécution** |
| **Middleware** | **intercepter / journaliser / modifier** les actions avant et après exécution |
| **Workflow orchestration** | workflows en graphe : **séquentiel, concurrent, group chat, handoff** |

**Capacités de tout agent :** function calling automatique · multi-tours (historique **local** ou **côté service**) · **sorties structurées** typées et validées · **streaming** · **outils du service** (code interpreter, file search, web search… selon le fournisseur).

⭐ **Foundry = fournisseur recommandé** grâce à l'**historique côté service** : la session persiste automatiquement entre les tours → idéal en production.
| Fournisseur | Historique côté service |
|---|---|
| **Foundry Agent Service** | ✅ |
| Azure OpenAI Responses / OpenAI Responses | ✅ |
| Azure OpenAI Chat Completion / OpenAI Chat Completion | ❌ |
| Anthropic Claude · Amazon Bedrock · GitHub Copilot · Ollama | ❌ |
→ Lien : **Responses = stateful**, **Chat Completions = stateless** (vu au début du parcours).
→ **Changer de fournisseur sans réécrire l'agent** : seule la config du client change.

Questions types : « Journaliser chaque appel d'outil de l'agent » → **middleware** · « Mémoire injectée dynamiquement » → **context providers** · « Fournisseur sans gestion manuelle de l'état » → **Foundry Agent Service** (historique côté service) · « Passer la main d'un agent à un autre » → **handoff** (workflow orchestration).

## 3. Créer un agent Foundry avec Agent Framework
- **Foundry Agent Service = fournisseur recommandé en production** : historique côté service, outils intégrés (code execution, file search), identité Azure.

**5 étapes :**
1. **Projet Foundry** : **endpoint du projet** + **nom du déploiement** du modèle
2. **Authentification** : `DefaultAzureCredential` (Azure CLI en dev, **identité managée** en prod) → **aucune clé en dur**
3. **Client de chat Foundry** (credential + endpoint + modèle) = pont vers Foundry Agent Service (auth, routage, sessions côté service)
4. **Agent** = **instructions** (prompt système : rôle, objectifs, contraintes) + **tools** optionnels (schémas **générés automatiquement**)
5. **Session + run** : la session = conteneur de l'état de conversation ; `run(message)` traite le prompt, **coordonne les appels d'outils**, renvoie la réponse

**Multi-tours :** un appel `run` = **un échange** ; la **session** relie les tours.
| | Historique côté service (Foundry) | Historique local |
|---|---|---|
| Stockage | Foundry Agent Service | mémoire de l'objet session |
| Redémarrage / scale-out | ✅ la conversation continue | ❌ perdue / non partagée |
| Usage | **production** | apps courtes ou sans état |

**Modes de réponse :**
| Mode | Comportement | Usage |
|---|---|---|
| **Non-streaming** (synchrone) | attend la fin → réponse complète | cas simple |
| **Streaming** (asynchrone) | flux de mises à jour partielles | **interfaces utilisateur** |
→ dans les deux cas : **`response.text`** = texte agrégé (≈ `output_text`).

Questions types : « Conversation conservée après redémarrage de l'app / plusieurs instances » → **historique côté service (Foundry)** · « Afficher la réponse au fur et à mesure » → **streaming** · « Auth sans clé, CLI en dev et identité managée en prod » → **DefaultAzureCredential**.

## 4. Ajouter des outils à l'agent
Sans outils → l'agent ne fait que générer du texte ; avec outils → il **agit**. **2 catégories :**

**1) Outils fournis par le service (Foundry exécute, aucun code) :**
| Outil | Rôle |
|---|---|
| **Code Interpreter** | Python en bac à sable (calculs, analyse) |
| **File Search** | recherche dans des documents uploadés |
| **Web search** | infos à jour sur Internet |
| **Hosted MCP Tools** | serveurs MCP appelés par le runtime du fournisseur |
| **Azure AI Search** | interroge un index via une **connexion Foundry** |
| **Foundry Toolboxes** | paquets d'outils **nommés et versionnés** gérés dans le projet |
- Certains en **préversion** (AI Search, Bing Grounding, SharePoint…), support limité hors Foundry.

**2) Fonctions personnalisées :** passées à l'agent à la création → le framework **inspecte la signature** et **génère le schéma** ; quand le modèle choisit l'outil, le framework **exécute la fonction et renvoie le résultat** au modèle (plus de boucle function_call manuelle comme au module 2).
- Décrire la fonction : **`Annotated[type, Field(description=...)]`** par paramètre + **docstring** = description de l'outil ; OU décorateur **`@tool(name=..., description=...)`** (+ schéma **Pydantic** possible).
- **Plusieurs outils** = liste de fonctions → le modèle **choisit seul** (pas de routage à coder).
- ⭐ **Approbation** : `@tool(approval_mode=...)` → l'agent **se met en pause** avant l'appel (actions irréversibles, coûteuses, sensibles). ≈ `require_approval` des MCPTool.
- ⭐ **Agent comme outil** : un agent interne converti en outil d'un agent coordinateur → délégation par domaine (→ module multi-agents).

**Bonnes pratiques :** descriptions **claires** (le choix de l'outil en dépend) · **annoter chaque paramètre** · retour **structuré et interprétable** · **un outil = une responsabilité** · **erreurs gérées** : renvoyer un **message d'erreur** au lieu de lever une exception.

Questions types : « Validation humaine avant un virement » → `@tool(approval_mode=...)` · « Contrôle précis de la structure d'entrée » → **schéma Pydantic** · « Un agent coordinateur délègue à un agent expert » → **agent comme outil** · « Le modèle n'appelle jamais le bon outil » → améliorer les **descriptions / annotations**.

## Exercice — ExpenseClaimAgent ✅ 28/11
**Dossier :** `exercise/` · **venv `~/azureAi/venv-af`** (agent-framework-core 1.12.1, agent-framework-foundry 1.10.3, azure-identity 1.25.3, pydantic 2) · `az` lié par symlink (AzureCliCredential) · projet ai103-chat-app + **gpt-4.1-mini** (aucune nouvelle ressource).
**Lancer :** `source ~/azureAi/venv-af/bin/activate && python agent-framework.py` → « Submit an expense claim »

**Code clé :**
```python
from agent_framework import tool, Agent
from agent_framework.foundry import FoundryChatClient
client = FoundryChatClient(project_endpoint=..., model=..., credential=AzureCliCredential())
async with Agent(client=client, name="ExpenseClaimAgent", instructions="...", tools=[submit_claim]) as agent:
    response = await agent.run([f"{prompt}: {data}"])
@tool(approval_mode="never_require")
def submit_claim(to: Annotated[str, Field(description="Who to send the email to")], subject: ..., body: ...): ...
```

**Résultat :** l'agent appelle `submit_claim(to="expenses@contoso.com", subject="Expense Claim", body=3 lignes + Total $215.40)` → **le framework exécute la fonction** → confirmation à l'utilisateur.

**Leçons :**
- **Aucun JSON Schema écrit** : le schéma vient des **annotations `Annotated` + `Field(description=...)`**.
- **Aucune boucle function_call** : `agent.run()` gère appel → exécution → retour au modèle (≈ 15 lignes vs ≈ 60 au module 2).
- `approval_mode="never_require"` ici ; `"always_require"` → pause pour approbation humaine (actions sensibles).
- Code **asynchrone** : `async with Agent(...)`, `await agent.run(...)`, `asyncio.run(main())`.
- Venv séparé par SDK (venv / venv-agents / venv-af) pour éviter les conflits de versions.

**Évaluation : 100 % ✅ (28/11)**
1. Étapes : **client** (`AzureAIAgentClient` / `FoundryChatClient`) → **agent** (`ChatAgent` / `Agent`) avec instructions + outils → **thread** (`AgentThread` / session) pour la conversation.
2. État de conversation + messages → **`AgentThread`** (session).
3. Outils personnalisés → **fonctions Python avec annotations de type et descriptions** passées au paramètre **`tools`** (pas le portail, pas des chaînes de connexion, pas de modification du modèle).
