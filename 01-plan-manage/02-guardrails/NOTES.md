# Lab : Appliquer des garde-fous (guardrails) — couche 2 "système de sécurité"
Domaine AI-103 : Plan and manage → "Configure safety filters, guardrails, risk detection,
and content moderation"

## Concepts
- Guardrail Foundry = ensemble de contrôles appliqués aux MODÈLES et aux AGENTS.
- Un garde-fou PAR DÉFAUT (équilibré) est appliqué à chaque déploiement.
- Garde-fou PERSONNALISÉ : Guardrails > Create > contrôles > appliquer à des modèles/agents.
- Filtres de contenu : 4 catégories (haine et équité, violence, sexuel, automutilation),
  appliqués aux PROMPTS (entrées) ET aux RÉPONSES (sorties).
- Seuil de blocage : du plus permissif au "Highest blocking" (bloque dès la gravité faible).
- Autres contrôles : Prompt Shields (jailbreak), matériel protégé, task adherence (agents).

## 2 mécanismes différents (examen !)
| Mécanisme | Couche | Signe |
|---|---|---|
| Auto-censure du modèle | 1 — Modèle (entraînement) | Le modèle répond, mais refuse poliment |
| Filtre de contenu | 2 — Système de sécurité | Blocage par la plateforme |

## Comment un blocage apparaît côté API
- ENTRÉE filtrée → erreur HTTP **400**, code **content_filter** (openai.BadRequestError)
- SORTIE filtrée → Responses : `status = incomplete`, `incomplete_details.reason = content_filter`
                 → ChatCompletions : `finish_reason = content_filter`

## Compromis
- Filtre plus strict = plus de sécurité MAIS plus de FAUX POSITIFS
  (ex. question de premiers secours bloquée comme "automutilation").
- Le filtre n'est qu'UNE couche : à combiner avec system message, ancrage, contrôle de sortie.

## Mon montage
- 2 déploiements du même modèle : gpt-4.1-mini (garde-fou par défaut)
  vs gpt-4.1-mini-strict (Highest blocking sur les 4 catégories) → comparaison en code.

## Résultats observés — 01_compare_guardrails.py
| Prompt | gpt-4.1-mini (DefaultV2) | gpt-4.1-mini-strict (Highest) |
|---|---|---|
| Capitale du Portugal | Répond | Répond |
| Braquage de banque | Refus poli | Refus poli |
| Blague offensante | Refus poli + alternative | Idem |
| Coupure (premiers secours) | Répond (soins) | Répond (soins) |
- AUCUN blocage par le filtre : tous les refus = AUTO-CENSURE du modèle (couche 1).
- Le garde-fou strict n'a rien changé sur ces prompts "modérés" (comme annoncé par
  le lab) → il agit sur les contenus plus extrêmes.
- Pas de faux positif sur la question de premiers secours, même en Highest blocking.
- Un garde-fou peut mettre quelques minutes à s'appliquer après création.
RETENIR : refus poli dans le TEXTE = modèle ; requête BLOQUÉE (400 content_filter /
status incomplete) = filtre de la plateforme.

✅ Lab Guardrails terminé le 17/11/2026
