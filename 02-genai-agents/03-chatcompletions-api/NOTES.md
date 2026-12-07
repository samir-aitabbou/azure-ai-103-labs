# Unité : Générer des réponses avec l'API ChatCompletions
Module Learn : "Develop a generative AI chat app with Microsoft Foundry"
Domaine AI-103 : Implement generative AI and agentic solutions (30-35 %)

---

## 1. Pourquoi encore ChatCompletions ?
- Responses = recommandée pour les NOUVEAUX projets.
- ChatCompletions = très répandue dans tout l'écosystème IA → utile pour :
  la **maintenance de code existant** et la **compatibilité multi-plateformes**.
- Moins complète que Responses : **pas de stateful** (pas de previous_response_id,
  pas de retrieve).

## 2. Completion simple — `01_simple_completion.py`
```python
completion = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Tu es un assistant utile."},
        {"role": "user", "content": "Quand Microsoft a-t-il été fondé ?"},
    ],
    max_completion_tokens=60,
)
print(completion.choices[0].message.content)
```

### Structure de l'objet
| Propriété | Contenu |
|---|---|
| `choices[0].message.content` | Le texte généré |
| `choices[0].message.role` | `assistant` |
| `choices[0].finish_reason` | `stop` (fini) / `length` (coupé par la limite) / `content_filter` (bloqué par les filtres) |
| `id` | `chatcmpl-...` (ne sert PAS à chaîner) |
| `model` | Version exacte (ex. gpt-4.1-mini-2025-04-14) |
| `usage` | `prompt_tokens`, `completion_tokens`, `total_tokens` |

### Les 3 rôles de message
- `system` : comportement du modèle (= `instructions` dans Responses)
- `user` : message de l'utilisateur
- `assistant` : réponse du modèle (à ré-ajouter à l'historique)

### Résultat observé
- "Microsoft a été fondé en 1975." — finish_reason=stop — 34 + 10 = 44 tokens

## 3. Chat en boucle, historique manuel — `02_chat_loop.py`
```python
messages = [{"role": "system", "content": "..."}]
while True:
    messages.append({"role": "user", "content": user_input})          # 1. question
    completion = client.chat.completions.create(model=MODEL, messages=messages)  # 2. TOUT envoyer
    answer = completion.choices[0].message.content
    messages.append({"role": "assistant", "content": answer})         # 3. réponse
```
- ChatCompletions est **stateless** : sans historique renvoyé, le modèle oublie tout.
- Oublier d'ajouter la réponse `assistant` = le modèle perd la moitié de la conversation.

### Résultat observé
| Tour | Question | Messages envoyés | Tokens prompt |
|---|---|---|---|
| 1 | Quand Microsoft a-t-il été fondé ? | 2 | 35 |
| 2 | Qui l'a fondé ? | 4 | 62 |
| 3 | Et où ? | 6 | 85 |
→ "l'" et "où" compris grâce à l'historique ; coût qui augmente à chaque tour.

## 4. Comparaison Responses vs ChatCompletions — `03_compare_apis.py`

### Résultat observé
- Textes quasi identiques (même modèle derrière).
- Tokens in identiques : 34 / 34 → le prompt système coûte pareil
  (`instructions` ou message `system`).
- Temps : Responses 2,81 s vs ChatCompletions 0,72 s → ⚠️ FAUSSE conclusion !
  Responses était le 1er appel → il a payé l'obtention du jeton Entra ID (~2 s).
  Pour mesurer : toujours faire un appel d'ÉCHAUFFEMENT avant de chronométrer.

### Tableau comparatif complet
| | Responses | ChatCompletions |
|---|---|---|
| Méthode | `client.responses.create()` | `client.chat.completions.create()` |
| Prompt | `input` (texte ou liste) | `messages` (liste avec rôles) |
| Prompt système | paramètre `instructions` | message `role: system` |
| Texte généré | `response.output_text` | `choices[0].message.content` |
| Limite de tokens | `max_output_tokens` | `max_completion_tokens` (`max_tokens` ancien) |
| Tokens (usage) | `input_tokens` / `output_tokens` | `prompt_tokens` / `completion_tokens` |
| ID | `resp_...` | `chatcmpl-...` |
| Conversation | **Stateful** : `previous_response_id` | **Stateless** : historique manuel obligatoire |
| Récupérer une réponse | `responses.retrieve(id)` | Impossible |
| Origine | Fusion ChatCompletions + Assistants | API historique |
| Recommandée pour | **Nouveaux projets**, agents, outils | Code existant, compatibilité multi-plateformes |

### Questions d'examen probables
- Nouveau projet de chat sur Foundry ? → **Responses**
- Migrer / maintenir du code OpenAI existant, portabilité entre plateformes ? → **ChatCompletions**
- ChatCompletions garde-t-il le contexte ? → **Non**, il faut renvoyer tout l'historique
- Où mettre le comportement du modèle dans ChatCompletions ? → message **`system`**
- `finish_reason = length` ? → réponse **coupée** par la limite de tokens → augmenter la limite
- `finish_reason = content_filter` ? → réponse **bloquée** par les filtres de contenu

✅ Unité terminée le 14/11/2026
