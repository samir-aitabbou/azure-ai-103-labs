# Unité : Générer des réponses avec l'API Responses
Module Learn : "Develop a generative AI chat app with Microsoft Foundry"
Domaine AI-103 : Implement generative AI and agentic solutions (30-35 %)

---

## 1. Qu'est-ce que l'API Responses ?
- Fusionne deux anciennes API : **ChatCompletions** + **Assistants**.
- **Stateful** : garde le contexte d'une conversation sur plusieurs tours.
- Fonctionne avec les modèles Azure OpenAI **et** les modèles Foundry directs
  (Phi, DeepSeek…) quand on passe par le project endpoint.
- Accessible via un client OpenAI-compatible (Foundry SDK ou OpenAI SDK).
- **Recommandée** par Microsoft pour les nouvelles apps (remplace ChatCompletions
  dans la plupart des cas).

## 2. Réponse simple — `01_simple_response.py`
```python
response = client.responses.create(model=MODEL, input="...")
print(response.output_text)
```
- `model` = **nom du déploiement**
- `input` = le prompt (texte… ou liste de messages, voir plus loin)

### Structure de l'objet response
| Propriété | Contenu |
|---|---|
| `output_text` | Le texte généré |
| `id` | Identifiant unique (`resp_...`) — sert à chaîner / récupérer |
| `status` | État, ex. `completed` |
| `usage` | Tokens : `input_tokens`, `output_tokens`, `total_tokens` |
| `model` | Modèle utilisé |

## 3. Instructions et paramètres — `02_instructions_params.py`
```python
client.responses.create(
    model=MODEL,
    instructions="Tu es un assistant...",  # = system prompt
    input="...",
    temperature=0.8,
    max_output_tokens=200,
)
```
| Paramètre | Rôle | Valeurs |
|---|---|---|
| `instructions` | Prompt système : rôle, ton, règles | texte |
| `temperature` | Aléatoire / créativité | 0.0 (déterministe) → 2.0 (très créatif) |
| `top_p` | Alternative à temperature (nucleus sampling) | 0 → 1 |
| `max_output_tokens` | Longueur max de la réponse (coût, latence) | entier |

- Règle : modifier **temperature OU top_p**, pas les deux.
- Tâche factuelle / extraction / code → temperature basse (0–0.3).
- Tâche créative → temperature haute (0.8–1.2).
- Les modèles de raisonnement (gpt-5-mini, o4-mini) peuvent ignorer/refuser temperature.

## ⚠️ Observation : hallucination
Question "Qu'est-ce que Microsoft Foundry ?" → gpt-4.1-mini a inventé
("programme d'accélération pour startups") car son entraînement est antérieur au nom.
→ Solutions : **grounding / RAG**, et l'évaluateur **Groundedness** pour détecter
les fabrications (compétence d'examen : "detecting fabrications").

### Résultat observé
- temperature 0.0 → 2 essais identiques ("NeuroPulse") = déterministe
- temperature 1.5 → 2 essais différents ("SynapseIQ" / "SynapseIA") = créatif

## 4. Conversation multi-tours — `03_multi_turn.py`
```python
r1 = client.responses.create(model=MODEL, instructions=..., input="Q1")
r2 = client.responses.create(model=MODEL, instructions=..., input="Q2",
                             previous_response_id=r1.id)   # chaînage
```
- Un modèle n'a **aucune mémoire** entre 2 appels : chaque requête est indépendante.
- `previous_response_id` : la Responses API (stateful) ré-injecte côté serveur
  le contexte de la réponse précédente.
- Les `instructions` ne sont PAS héritées : il faut les renvoyer à chaque appel.

### Résultat observé
- Tour 2 SANS previous_response_id → hors sujet (batteries lithium-ion)
- Tour 2 AVEC previous_response_id → exemple de ML cohérent (reconnaissance de chats)
- Tokens in : 35 sans contexte → 99 avec contexte (×3)

### ⚠️ Fenêtre de contexte et coût
Le contexte envoyé à CHAQUE requête = concaténation de :
- instructions système (+ règles de sécurité)
- prompt actuel
- historique de la conversation (user + assistant)
- schémas des outils (functions, OpenAPI, MCP)
- sorties des outils (recherche, code interpreter, fichiers)
- mémoire / documents récupérés (RAG, file search)
→ Tout est tokenisé et **facturé à chaque tour** ; le stateful gère l'état
  mais ne réduit PAS le coût. Conversations longues = coût et latence qui grimpent.

## 5. Chat interactif en boucle — `04_chat_loop.py`
```python
last_response_id = None
while True:
    user_input = input("Toi : ")
    if not user_input.strip(): continue        # valider l'entrée
    if user_input.lower() == "quit": break
    response = client.responses.create(model=MODEL, instructions=INSTRUCTIONS,
        input=user_input, previous_response_id=last_response_id)
    last_response_id = response.id              # mémoriser pour le tour suivant
```
- Le modèle reçoit à chaque tour : instructions + nouvelle entrée + réponse(s) précédente(s).

### Résultat observé
- Tour 2 "il est né quand ?" → le modèle a résolu "il" grâce au contexte.
- Tokens in : 34 → 108 (le contexte grossit à chaque tour).
- ⚠️ HALLUCINATION sur une personne réelle : "Samir AIT-ABBOU" présenté comme
  homme politique algérien né en 1964 → totalement inventé, dit avec assurance,
  puis RENFORCÉ au tour 2 (le contexte contient sa propre invention).

### Contre-mesures (programme AI-103)
- Instructions : "Si tu ne sais pas, dis-le" → autoriser le refus
- Grounding / RAG : répondre uniquement à partir de sources fournies
- Évaluateur Groundedness : détecter les fabrications
- Guardrails Foundry : filtres de contenu et de sécurité

### Test bonus : instruction anti-hallucination
Instruction ajoutée : "Si tu ne connais pas une personne ou un fait avec certitude,
dis-le clairement au lieu d'inventer."
→ ÉCHEC : nouvelle invention, DIFFÉRENTE (homme politique français, PCF, député
Alpes-Maritimes) au lieu de "algérien, né en 1964".
Leçons :
- Une instruction seule ne garantit pas l'absence d'hallucination.
- Réponses contradictoires à la même question = signe d'hallucination.
- Petits modèles + temperature par défaut (~1) = plus de fabrications.
- Vraie solution pour les faits : GROUNDING (RAG / Azure AI Search) + évaluation.

## 6. Historique manuel + retrieve — `05_manual_history.py`
```python
history = [{"type": "message", "role": "user", "content": "Q1"}]
r1 = client.responses.create(model=MODEL, input=history)   # input = LISTE
history += r1.output                                          # ajoute la réponse
history.append({"type": "message", "role": "user", "content": "Q2"})
r2 = client.responses.create(model=MODEL, input=history)

old = client.responses.retrieve(r1.id)                        # récupérer par ID
```

### previous_response_id vs historique manuel
| | previous_response_id | Historique manuel |
|---|---|---|
| Qui garde le contexte ? | Le serveur (stateful) | Ton code (liste de messages) |
| Simplicité | Très simple | Plus de code |
| Contrôle du contexte | Faible | Total |
| Cas d'usage | Chat classique | Élaguer l'historique (limite de tokens), filtrer des messages, sauvegarder / restaurer depuis une base de données |

- `input` accepte un **texte** OU une **liste de messages** (`type`, `role`, `content`).
- `response.output` = liste d'éléments de sortie (à ajouter à l'historique).
- `responses.retrieve(id)` : les réponses sont stockées côté serveur et récupérables par ID.

### Résultat observé
- Tour 2 cohérent (recommandation de films) sans previous_response_id → 3 messages envoyés.
- retrieve(r1.id) → texte du tour 1 récupéré à l'identique.

## 7. Streaming — `06_streaming.py`
```python
stream = client.responses.create(model=MODEL, input="...", stream=True)
for event in stream:
    if event.type == "response.output_text.delta":   # morceau de texte
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":         # fin du flux
        response_id = event.response.id              # pour chaîner la conversation
```
- But : éviter l'effet "appli gelée" → l'utilisateur voit le texte arriver
  progressivement (meilleure latence PERÇUE).
- Événements clés : `response.output_text.delta` (texte) et `response.completed` (fin + ID).
- On peut continuer une conversation en streaming grâce à l'ID récupéré à la fin.

### Résultat observé
- Premier mot : 2,09 s / réponse complète : 2,68 s → génération elle-même ~0,6 s.
- Les ~2 s de démarrage = obtention du jeton Entra ID (DefaultAzureCredential appelle
  `az` au 1er appel) + connexion HTTPS + traitement du prompt.
- Le streaming n'accélère PAS le démarrage ; en prod : managed identity + client
  réutilisé → jeton en cache, coût payé une seule fois.

## 8. Asynchrone — `07_async.py`
```python
from openai import AsyncOpenAI
from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider

client = AsyncOpenAI(base_url=ENDPOINT, api_key=token_provider)

async def ask(p):
    r = await client.responses.create(model=MODEL, input=p)
    return r.output_text

results = await asyncio.gather(*(ask(p) for p in prompts))   # en parallèle
```
- `AsyncOpenAI` + `await` = appels non bloquants.
- Le gain vient de `asyncio.gather` (plusieurs requêtes simultanées) :
  un seul `await` dans `asyncio.run()` = même durée qu'en synchrone.
- Client async → credential async : `azure.identity.aio` (+ paquet `aiohttp`).
- Le streaming existe aussi en async : `async for event in stream`.

### Résultat observé
- Séquentiel (3 requêtes) : 3,73 s
- Parallèle (asyncio.gather) : 1,11 s → ~3,4× plus rapide ≈ durée d'1 seule requête.

---

## 9. RÉSUMÉ DE L'UNITÉ (à relire avant l'examen)
| Besoin | Solution |
|---|---|
| Réponse simple | `responses.create(model, input)` → `output_text` |
| Rôle / comportement du modèle | `instructions` (system prompt) |
| Réponses reproductibles | `temperature` basse (0) |
| Réponses créatives | `temperature` haute (0.8–1.5) |
| Limiter longueur / coût | `max_output_tokens` |
| Conversation simple | `previous_response_id` (stateful, côté serveur) |
| Contrôler / élaguer / sauvegarder le contexte | Historique manuel (`input` = liste de messages) |
| Retrouver une réponse passée | `responses.retrieve(id)` |
| Éviter l'effet "appli gelée" | `stream=True` (+ `response.completed` pour l'ID) |
| Beaucoup de requêtes rapidement | `AsyncOpenAI` + `asyncio.gather` |
| Modèle non-OpenAI (Phi, DeepSeek…) | Responses API via project endpoint |

### Questions d'examen probables
- API recommandée pour une nouvelle app de chat ? → **Responses**
- Responses API combine quelles API ? → **ChatCompletions + Assistants**
- Garder le contexte sans gérer l'historique ? → **previous_response_id**
- Limiter les tokens d'une longue conversation ? → **historique manuel + élagage**
- L'utilisateur trouve l'app lente pendant la génération ? → **streaming**
- Traiter de nombreuses requêtes en même temps ? → **client async + gather**
- Le stateful réduit-il le coût ? → **NON**, tout le contexte est re-facturé à chaque tour
- Le modèle invente des faits ? → **grounding/RAG + évaluateur Groundedness**
  (une simple instruction ne suffit pas, testé !)

✅ Unité terminée le 14/11/2026
