# Module 3 — Intégrer des outils MCP aux agents Azure AI

## 1. Introduction
- Problème : intégrer et maintenir à la main de nombreux outils (API, bases de données, services internes) devient complexe.
- **MCP (Model Context Protocol)** : protocole standard. Un **serveur MCP** expose un **catalogue d'outils** ; un **client MCP** les **découvre** (`list_tools`) puis les **appelle** (`call_tool`).
- Avantage : outils **dynamiques**. On ajoute ou modifie un outil sur le serveur → l'agent le voit sans changer son code. Le serveur est réutilisable par plusieurs agents (robuste, évolutif, maintenable).
- Scénario : assistant d'inventaire pour un distributeur de cosmétiques (stocks + ventes hebdo → recommandations restock / déstockage).
- Lien avec le module 1 : une **toolbox** Foundry = un endpoint MCP géré → les appels y apparaissent en `mcp_call`.

## 2. Comprendre la découverte d'outils MCP
**3 avantages de MCP :**
1. **Découverte dynamique d'outils** : le serveur fournit automatiquement la liste des outils avec leurs descriptions. On intègre « une fois », alors qu'une API classique demande du code à chaque intégration et à chaque changement.
2. **Interopérabilité entre LLMs** : on change ou compare de modèle sans refaire les intégrations.
3. **Sécurité standardisée** : authentification cohérente sur tous les serveurs MCP (pas une clé ou un protocole par API).

**Découverte dynamique** : l'agent interroge un serveur MCP centralisé (= catalogue dynamique) au lieu d'avoir les outils codés en dur.
→ outils ajoutés, mis à jour ou supprimés **côté serveur**, sans modifier ni redéployer l'agent ; toujours la dernière version ; la complexité passe de l'agent à un service dédié.

**Pipeline :**
1. Le **serveur MCP** héberge les fonctions exposées avec `@mcp.tool()` (les « tools » sont une **primitive** MCP).
2. Le **client MCP** se connecte, **découvre** les outils (`list_tools`) et génère des **wrappers de fonctions**.
3. Ces wrappers sont ajoutés aux définitions d'outils de l'**agent Azure AI**, qui les utilise pour répondre.

**Pourquoi :** scalabilité · modularité (l'agent délègue) · maintenance (gestion centralisée, moins de duplication) · flexibilité (agrège différents outils et workflows).
Cas d'usage typique : outils qui évoluent vite, ou nombreuses équipes qui gèrent des API différentes.

## 3. Intégrer des outils avec un serveur et un client MCP
**Serveur MCP** = registre des outils
- `mcp = FastMCP("server-name")` ; chaque outil est une fonction décorée par `@mcp.tool()`.
- FastMCP génère automatiquement les définitions d'outils à partir des **type hints** et des **docstrings** → elles doivent être précises (la docstring devient la description lue par le modèle).
- Les définitions sont servies au client à la demande → on modifie ou ajoute des outils **sans redéployer l'agent**.

**Client MCP** = pont serveur ↔ Foundry Agent Service ; il ouvre une **session cliente** (`ClientSession` + `session.initialize()`), puis :
1. **Découvre** les outils : `session.list_tools()`
2. **Génère des stubs** : un wrapper **async** par outil, qui appelle `session.call_tool(tool_name, tool_args)`
3. **Inscrit** ces fonctions dans l'agent

**Les 6 étapes de l'intégration (ordre à connaître) :**
1. Le serveur héberge les outils `@mcp.tool`
2. Le client ouvre une connexion (session) vers le serveur
3. `session.list_tools()` récupère les définitions
4. Chaque outil est encapsulé dans une **fonction async** qui appelle `session.call_tool`
5. Les outils sont déclarés comme **`FunctionTool`**
6. Les `FunctionTool` sont enregistrés dans les outils de l'agent (`PromptAgentDefinition(tools=[...])`)

⚠️ Ici l'agent ne voit que des **FunctionTool** → c'est **notre client** qui exécute (`function_call` → `call_tool` → `function_call_output`), comme dans le module 2.
→ Bénéfice : séparation nette entre la gestion des outils (serveur) et la logique de l'agent.

## Exercice — Partie 1 : serveur MCP distant (Microsoft Learn) ✅ 21/11
**Dossier :** `exercise-inventory/` · venv `venv-agents` (+ mcp, fastmcp, uvicorn) · script `01_remote_mcp_agent.py`
- `MCPTool(server_label="api-specs", server_url="https://learn.microsoft.com/api/mcp", require_approval="always")`
- Agent créé en code (`create_version`, "MyAgent") → question sur `az containerapp create` avec une identité managée.

**Items observés :**
| Tour | Items | Sens |
|---|---|---|
| 1 | `mcp_list_tools`, `mcp_approval_request` | Foundry découvre les outils ; appel de `microsoft_docs_search` **suspendu** |
| 2 | `mcp_call`, `message` | après `mcp_approval_response(approve=True)` → Foundry appelle le serveur → réponse sourcée |

- L'approbation est renvoyée avec `previous_response_id=response.id` (on continue la réponse suspendue).
- Aucun code de client MCP : c'est Foundry qui joue le client.

## Exercice — Partie 2 : serveur MCP local « Inventory » + client ✅ 21/11
**Fichiers :** `server.py` (FastMCP, 2 outils) · `client.py` (client MCP + agent "inventory-agent")
**Lancer :** `cd exercise-inventory && source ~/azureAi/venv-agents/bin/activate && python client.py` (le client lance lui-même server.py en **stdio**)

**Chaîne :** `FastMCP("Inventory")` + `@mcp.tool()` → `stdio_client(StdioServerParameters)` → `ClientSession.initialize()` → `list_tools()` → wrapper async par outil (`session.call_tool`) → `FunctionTool` par outil → `create_version(..., tools=mcp_function_tools)` → boucle `function_call` → `call_tool` → `FunctionCallOutput(output=result.content[0].text)`.

**Résultats (règles dans les instructions : restock si stock < 10 et ventes > 15 ; déstockage si stock > 20 et ventes < 5) :**
| Prompt | Appel | Résultat |
|---|---|---|
| Inventaire | `get_inventory_levels` | 10 produits |
| Restock ? | `get_weekly_sales` uniquement | Moisturizer, Shampoo, Skin Serum |
| Déstockage ? | **aucun** | Body Spray, Cleanser |
→ Conversation **stateful** : l'agent n'appelle un outil que si l'info manque dans le contexte.

**Corrections apportées au code du lab :**
- `input_list` remise à zéro **à chaque tour** (le lab la crée une seule fois → les anciens outputs seraient renvoyés).
- Outputs renvoyés avec `conversation=` et non `previous_response_id` (piège « No tool output found »).
- `command=sys.executable` au lieu de `"python"` → le serveur tourne avec le même venv.
- `show_banner=False` : sinon la bannière de FastMCP corrompt le protocole stdio.

**Points d'examen :**
- Transports MCP : **stdio** (serveur local lancé par le client) vs **HTTP** (serveur distant).
- Les définitions d'outils viennent des **type hints + docstrings** → la docstring = la description lue par le modèle.
- Le résultat de `call_tool` est un objet → on extrait `result.content[0].text`.
