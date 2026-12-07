# Parcours 2 · Module 4 — Agents enrichis par les connaissances avec Foundry IQ

**Objectifs :** RAG pour les agents · Foundry IQ = plateforme de connaissances **partagée** entre agents · sources de données (Azure AI Search, Blob Storage, SharePoint, OneLake) · instructions d'agent pour des **réponses citées** · test et suivi de la récupération en production.

## 1. Présentation
**Problème :** la valeur d'un agent vient de l'accès aux **connaissances de l'organisation** (politiques, procédures, docs produit, articles de support, expertise métier).

**Limites d'un agent sans connaissances :**
- pas d'accès aux **données privées**
- limité par la **date de coupure** du modèle
- réponses **génériques**, sans contexte métier
- sans base factuelle → **informations incorrectes** (hallucinations)

**Difficulté d'ingénierie du RAG maison :** connexion aux sources, **stratégie de chunking**, **base vectorielle**, **contrôle d'accès** → et chaque équipe refait le même travail.

**Foundry IQ** = **plateforme de connaissances unifiée** de Microsoft :
- au lieu d'un pipeline RAG par projet → **bases de connaissances partagées**
- **plusieurs agents** utilisent la même base de connaissances
- toute amélioration de la base **profite immédiatement à tous les agents connectés**

## 2. Comprendre RAG pour les agents
**5 limites d'un agent simple :**
| Limite | Impact | Exemple |
|---|---|---|
| Date de coupure des connaissances | pas d'infos récentes | nouvelles fonctionnalités, politiques mises à jour |
| Pas d'accès aux données privées | réponses génériques | procédures internes, specs produit |
| Manque de contexte | conseils hors sujet | ignore les exigences de sécurité / circuits d'approbation |
| Réponses inventées | risque conformité / sécurité | faux mais affirmé avec assurance |
| Passage à l'échelle | effort dupliqué | chaque équipe reconstruit son RAG |

**RAG = 3 étapes :**
1. **Retrieve** : rechercher le contenu pertinent dans les bases de connaissances
2. **Augment** : combiner ce contenu avec la question → contexte factuel
3. **Generate** : le modèle répond (connaissances d'entraînement + contenu récupéré)
→ on passe de données d'entraînement **statiques** à une récupération **dynamique**.

**3 bénéfices :**
- **Mises à jour en temps réel** sans réentraînement
- **Transparence des sources** (citations) → confiance + vérification
- **Ancrage factuel (grounding)** → moins d'hallucinations, conformité

**Limite :** construire un RAG demande de l'expertise → **Foundry IQ** = plateforme de connaissances prête à l'emploi.
Lien lab : `02-genai-agents/07-optimize-performance/02_rag_manual.py` = RAG fait à la main (embeddings + cosinus).

Question type : « Agent à jour sur les politiques qui changent souvent, sans réentraîner » → **RAG** (pas fine-tuning).

## 3. Découvrir Foundry IQ
**Foundry IQ** = plateforme de connaissances **gérée** pour agents, **construite sur Azure AI Search** → du RAG en **service partagé**.
- RAG classique : un index par source **et par agent**. Foundry IQ : bases de connaissances créées **une fois**, connectées à **n'importe quel agent**.
- On se concentre sur **quelles** informations l'agent consulte, pas sur **comment** il les récupère.

**Base de connaissances = organisée par domaine métier** (« Product Documentation », « HR Policies »), pas par emplacement technique (« SharePoint site A », « Blob container B »). Une base peut agréger : SharePoint + Blob + OneLake + un index AI Search existant.

**Ajout d'une source de données (automatique) :**
1. **Discovery** : analyse l'emplacement de stockage
2. **Processing** : chunking + embeddings (recherche sémantique)
3. **Indexing** : contenu interrogeable via la base
4. **Monitoring** : un changement de document déclenche une **réindexation automatique**
→ configuré **une fois par source** ; tous les agents connectés en profitent.

**Récupération intelligente intégrée (sans code) :**
1. **Analyse la requête** (« politique de retour pour articles abîmés » ≠ « liste de toutes les politiques »)
2. **Choisit la stratégie** : question factuelle simple → mots-clés ; question complexe → **sémantique + expansion de requête**
3. **Classe** par score de pertinence → moins de tokens
4. **Citations** des documents sources

**Connexion d'un agent = un `MCPTool`** (Foundry IQ utilise **MCP**) :
```python
knowledge_tool = MCPTool(
    server_label="product-docs",
    server_url=f"{search_endpoint}/knowledgebases/product-documentation/mcp")
agent = project_client.agents.create_version(agent_name="product-support-agent",
    definition=PromptAgentDefinition(model="gpt-4o-mini",
        instructions="Answer product questions using the knowledge base. Always cite your sources.",
        tools=[knowledge_tool]))
```
URL à retenir : `{search_endpoint}/knowledgebases/<nom-base>/mcp`

**Partage :** base « Product Docs » → agent support + agent développeur ; base « HR Policies » → assistant employé uniquement. Chaque agent n'accède **qu'aux bases dont il a besoin** ; toute amélioration d'une base profite à **tous ses agents**.

## 4. Configurer les sources de données des bases de connaissances
**6 types de sources :**
| Source | Accès | Idéal pour |
|---|---|---|
| **Index Azure AI Search** | indexé | réutiliser un index existant ; classement sémantique, profils de score, facettes, filtres, multilingue |
| **Azure Blob Storage** | direct | fichiers dans Azure (PDF, DOCX, TXT, MD, HTML) — **pas d'index à créer/maintenir** ; organiser par conteneurs (sujet / niveau d'accès) |
| **Web (Bing)** | temps réel | actualités, prix, disponibilité, infos changeantes, hors base interne ⚠️ **moins de contrôle sur les sources** |
| **SharePoint remote** | temps réel | contenu SharePoint live avec **gouvernance M365** |
| **SharePoint indexé** | indexé | recherche avancée via un index Azure AI Search, pipelines personnalisés |
| **OneLake** | direct | données **non structurées** du lakehouse **Microsoft Fabric** (rapports BI, docs de datasets, résultats d'analyses) |

**SharePoint : remote vs indexé**
| | Remote | Indexé |
|---|---|---|
| Accès | requêtes en temps réel | index prétraité |
| Rapidité | dépend de SharePoint | **plus rapide** |
| Maintenance | aucun index | mises à jour d'index |
| Recherche avancée | limitée | toutes les capacités d'Azure AI Search |
| Fraîcheur | **toujours à jour** | selon le calendrier d'indexation |
| Permissions | **respecte les permissions SharePoint automatiquement** | configurées à l'indexation |
- Remote = chemin le plus simple, sans besoin de recherche avancée.
- Indexé = analyseurs personnalisés (terminologie métier), enrichissement par services IA, fusion avec d'autres sources.

**Guide de choix :**
| Données… | Besoin… | Choix |
|---|---|---|
| dans SharePoint | simple, toujours à jour | **SharePoint remote** |
| dans SharePoint | recherche avancée, pipelines | **SharePoint indexé** |
| fichiers dans Azure | accès direct aux fichiers | **Blob Storage** |
| dans Microsoft Fabric | contenu du lakehouse | **OneLake** |
| déjà indexées | investissement existant dans AI Search | **Index Azure AI Search** |
| publiques et actuelles | contenu web en temps réel | **Web** |

⚠️ On peut **combiner plusieurs sources dans une même base** (ex. SharePoint en principal + Web pour l'actualité).
Quand la vérification des sources est critique → privilégier des sources **indexées et vérifiées** plutôt que le Web.

## 5. Configurer la récupération avec Foundry IQ
**Problème :** un index parfait ne suffit pas → si les instructions sont vagues, le comportement est incohérent.
| Comportement | Exemple | Verdict |
|---|---|---|
| Répond depuis les données d'entraînement | « la plupart des entreprises offrent 2-3 semaines » | ❌ générique, faux pour l'entreprise |
| Cherche mais ne cite pas | « 15 jours de congés » | ❌ invérifiable, pas de responsabilité |
| **Cherche + cite + reste ancré** | « 15 jours … 【source】 » | ✅ seul acceptable |

**Les instructions = le contrat de récupération.** `"Answer HR questions using the knowledge base."` est trop vague (ni quand, ni comment).
**Instructions efficaces = 3 éléments :**
1. **Quand récupérer** : TOUJOURS chercher dans la base, JAMAIS répondre depuis les données d'entraînement
2. **Format de citation** exact : `【doc_id:search_id†source_name】`
3. **Repli** si non trouvé : « I don't have that information in our current documentation. Please contact HR… »

**Tester systématiquement :**
| Type de requête | Exemple | Attendu |
|---|---|---|
| Factuelle simple | « Quelle est la politique de congés ? » | récupération directe + citation |
| Synthèse | « Différences entre types de congés ? » | plusieurs docs, **plusieurs citations** |
| Hors base | « Quel temps fait-il ? » | **repli** « je n'ai pas l'info » |
| Ambiguë | « Et les avantages ? » | **clarification** ou sujet le plus pertinent |

**4 critères de qualité :** **ancrage** (vient de la base) · **citation** (chaque affirmation) · **pertinence** · **complétude**. Si un critère échoue → affiner les instructions, clarifier les cas limites, itérer.

**Instructions selon le type d'agent :**
- **Support client** : précision max → chercher à chaque question, citer, « Let me connect you with a specialist » plutôt que deviner.
- **Assistant de recherche interne** : chercher dans **toutes** les bases, **synthétiser** plusieurs sources, citer tout, indiquer un **niveau de confiance**, suggérer des sujets liés.
- **Expert spécialisé (conformité)** : périmètre restreint, citer document **et section**, renvoyer l'interprétation juridique à l'équipe, noter la **date d'effet** des politiques.
→ Modèle : **périmètre** + **exigences de récupération** + **standard de citation** + **cas limites** explicites.

**Production — indicateurs à surveiller :**
- fréquence des **citations**
- fréquence des **replis** (« je ne sais pas »)
- **types de requêtes** les plus fréquents
- **précision de récupération** (les documents récupérés contiennent-ils la réponse ?)
→ affiner les instructions, enrichir la base, ajuster la recherche : **amélioration itérative sur l'usage réel**.

⚠️ L'exemple du cours utilise `extra_body={"agent": {...}}` → **déprécié**, on utilise `"agent_reference"` (vu au module 1).

## Tarifs Foundry IQ (= Azure AI Search) — vu avant l'exercice
| Option | Facturation | Usage |
|---|---|---|
| **Serverless** | à l'usage : Compute Units (≈1 vCPU + 8 Go RAM) ≈ 0,27 $/CU-h + stockage/Go | trafic **variable / peu fréquent**, pas de planification de capacité |
| **Dedicated** (Free, Basic, S1, S2, S3, L1, L2) | capacité réservée (Basic ≈ 74 $/mois ; S1 ≈ 245 $) | trafic **constant / élevé** ; Basic : 15 index, 15 Go, ≤ 3 unités de scale |
- Options payantes : **récupération agentique** (tokens ; 50 M gratuits/mois), **semantic ranker** (1 000 requêtes gratuites/mois puis 1 $ / 1 000 ; **pas en Free**), extraction d'images, custom entity lookup.
- **SharePoint remote** et **Web** : frais séparés.
- Agentic retrieval ≠ semantic ranker : le premier = pipeline RAG multi-tours qui planifie et réfléchit sur ses requêtes ; le second = reclassement sémantique d'une requête simple.
- Service créé pour le lab : `ai103-samir-search` (rg-ai103) → niveau **Serverless** (≈ 0,255 $/CU-h + 0,259 $/Go/mois ; 0 $ au repos hors stockage). Connexion Foundry : `ai103-samir-search`.
- **Clés Azure AI Search** : 2 **admin keys** (accès complet, 2 pour permettre la rotation sans coupure) + **query keys** (lecture seule, pour les applications clientes). API Access control : API keys / RBAC / **Both**. En production → RBAC + identité managée, sans clé.
- **Rotation sur fuite** : basculer les applications sur la secondaire → régénérer la primaire → rebasculer → régénérer la secondaire. (Vécu en lab : clés collées par erreur → régénérées.)

## Exercice — Intégrer un agent à Foundry IQ (partie portail) ✅ 21/11
**Ressources (toutes en swedencentral, rg-ai103) :**
- Service Search `ai103-samir-search` (**Serverless**), URL `https://ai103-samir-search.search.windows.net`
- Compte de stockage (Standard, **LRS**, accès anonyme désactivé) → conteneur privé `contosoproducts` (3 PDF Contoso : tentes, sacs à dos, accessoires)
- Base de connaissances `ks-contosoproducts` + source de connaissances `ks-contosoproducts` (type **Azure Blob Storage**, auth **API Key**, extraction **minimal**, embedding `text-embedding-3-small`, chat `gpt-4.1-mini`, reasoning effort **Minimal**)
- Agent `product-expert-agent` (gpt-4.1-mini) + Knowledge → Foundry IQ (connexion `ai103-samir-search`)

**Étapes clés :**
1. Agent créé + instructions de récupération (ALWAYS search, cite sources, dire clairement si non trouvé) → **Save**
2. Knowledge → Connect to Foundry IQ → **Create new resource** (service Search)
3. Stockage + upload des PDF ; Search → **Keys → API Access control = Both**
4. Knowledge → **Create a knowledge base** → Add sources → Azure Blob Storage → statut **Creating → Active** (discovery, chunking, embeddings, indexation)
5. Connexion du projet (Manage → Connections → ai103-samir-search) → **Key authentication** → coller l'admin key
6. Agent → Knowledge → Add Foundry IQ (connexion + base) → tests dans le playground

**Résultat :** « backpacks in XL » → 4 modèles (TrailMaster 45L, Alpine Trekker 50L, Expedition Pro 65L, Summit Master 75L) avec specs + prix + citations `【4:0†source】…` = chunks récupérés.

**Points d'examen :**
- Deux modèles dans une base de connaissances : **embedding** (vectoriser les chunks) + **chat completions** (planifier la requête et router vers les sources = récupération agentique).
- **Retrieval reasoning effort** Minimal / Low / Medium : plus de planification → plus pertinent mais plus lent.
- Une **source de connaissances** (ex. Blob) ≠ une **base de connaissances** (regroupe une ou plusieurs sources, c'est elle que l'agent interroge).
- Encryption settings = **CMK** (clé gérée par le client dans Key Vault), optionnel.

## Exercice — partie code ✅ 21/11
**Dossier :** `exercise/` (venv-agents) · `.env` (PROJECT_ENDPOINT, AGENT_NAME)
- `00_show_agent.py` : lit la définition réelle → 2 outils **mcp** : toolbox (web_search) + `kb-ks-contosoproducts-351vx` → `https://ai103-samir-search.search.windows.net/knowledgebases/ks-contosoproducts/mcp` avec `project_connection_id` (la connexion porte la clé).
  → Le portail/VS Code n'affichait que la toolbox : la base de connaissances est un **MCPTool séparé**.
- `01_require_approval.py` : crée la **v4** = copie de la dernière version avec `require_approval: "always"` **uniquement** sur l'outil kb (le portail ne propose pas ce réglage ; le lab passe par VS Code). ⚠️ Un Save dans le portail sur une ancienne version recréerait une version sans approbation.
- `agent_client.py` : `agents.get(agent_name)` → `conversations.create` → `conversations.items.create(message)` → `responses.create(conversation, agent_reference, input="")` → boucle **`mcp_approval_request`** → `mcp_approval_response` (ajoutée **dans la conversation**) → nouvelle réponse.

**Observé :**
- outil MCP de la base : **`knowledge_base_retrieve`**, arguments `query_variants` = plusieurs reformulations → **récupération agentique / expansion de requête**
- items après approbation : `mcp_call` → `message` ; réponses détaillées et ancrées dans les PDF

**Erreurs :**
- Script bloqué dans **ManagedIdentityCredential** (sonde IMDS 169.254.169.254, inexistante hors VM Azure) → `DefaultAzureCredential(exclude_managed_identity_credential=True)`. DefaultAzureCredential = **chaîne ordonnée** (Environment → Workload → Managed Identity → … → Azure CLI…).
- **429 rate_limit_exceeded** (TPM du déploiement) : le RAG consomme beaucoup (chunks + historique + planification de requêtes). Effet de bord : message ajouté à la conversation **avant** l'échec → questions orphelines.
  Solutions : attendre / **retry avec backoff exponentiel** (en-tête `Retry-After`), **augmenter le TPM**, réduire les tokens (reasoning effort, moins d'historique), **PTU** pour un débit garanti.
- Les citations `【…†source】` sont présentes dans le playground ; dans le terminal, elles apparaissent comme des espaces vides avant le point (marqueurs / annotations).

**Nettoyage (21/11)** — ordre : dépendants → ressources
1. agent `product-expert-agent` supprimé
2. connexions du projet `kb-ks-contosoproducts-351vx` + `ai103-samir-search` supprimées
3. service Search `ai103-samir-search` supprimé (seul coût réel, Serverless)
4. compte de stockage supprimé
Conservés : rg-ai103, ai103-samir-resource, gpt-4.1-mini, text-embedding-3-small, travel-agent, weather-agent.
