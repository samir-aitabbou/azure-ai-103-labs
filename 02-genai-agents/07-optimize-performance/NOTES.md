# Module : Optimiser les performances d'un modèle d'IA générative
Domaine AI-103 : Implement generative AI and agentic solutions
Compétences : "Tune generation behavior", RAG, choix de stratégie

---

## 1. Introduction — le scénario (agence de voyage)
Un modèle de base "brut" donne des réponses correctes mais ne répond pas aux
exigences métier. Qualité, exactitude et cohérence dépendent de la façon dont
on le CONFIGURE et l'AUGMENTE.

| Besoin | Problème de fond | Stratégie |
|---|---|---|
| Ton de l'entreprise | Style / comportement | Prompt engineering |
| Infos exactes (catalogue d'hôtels) | Connaissances manquantes | RAG |
| Format cohérent entre interactions | Comportement constant | Fine-tuning (si le prompt ne suffit pas) |

- Stratégies COMPLÉMENTAIRES, du plus rapide/moins cher au plus long/coûteux :
  Prompt engineering → RAG → Fine-tuning
- Règle : toujours commencer par la moins coûteuse.

---

## 2. Prompt engineering — `01_prompt_patterns.py`
Le levier le plus accessible : aucune infrastructure, aucune donnée d'entraînement,
itération immédiate.

### Composants d'un prompt
| Composant | Rôle |
|---|---|
| System message (`instructions` / role system/developer) | Rôle, limites, ton, format, sécurité |
| User message | La question / l'entrée |
| Assistant message | Réponses précédentes (multi-tours) |
| Examples | Paires entrée/sortie illustrant le format attendu |

### Checklist du system message
1. Rôle de l'assistant + résultat attendu
2. Limites : sujets/actions/contenus à éviter
3. Format de sortie (simple et constant)
4. Politique "en cas de doute" (ambigu, hors sujet, info manquante → question de clarification)
⚠️ Influence le modèle mais NE GARANTIT PAS la conformité → tester, itérer,
   combiner avec filtres de contenu et évaluations (vu : l'instruction anti-hallucination
   a échoué dans mon test "Samir AIT-ABBOU").

### Les patterns
| Pattern | Principe | Quand l'utiliser |
|---|---|---|
| Persona | "Tu es un expert en X" | Changer de perspective / de ton |
| Format (template) | Donner la structure de sortie | Sortie constante, à parser par l'app |
| Chain of thought | "Raisonne étape par étape" | Raisonnement, calcul, logique |
| Décomposition | Découper en sous-étapes (extraire les faits PUIS répondre) | Tâches complexes multi-parties |
| Zero-shot | Aucun exemple | Tâche simple et claire |
| One-shot / Few-shot | 1 / quelques exemples entrée→sortie | Imposer un format ou des libellés précis |
- Chain of thought = pour les modèles SANS raisonnement intégré ; les modèles de
  raisonnement (série o, gpt-5-mini) le font en interne.
- Délimiteurs (`---`, titres Markdown, balises XML) : séparer instructions / contenu / exemples.
- **Biais de récence** : la fin du prompt pèse plus → répéter l'instruction clé à la fin.

### Paramètres
- `temperature` : bas (0.2) = factuel / déterministe ; haut (0.7) = créatif
- `top_p` : limite aux tokens les plus probables (0.9 = 90 % de probabilité cumulée)
- Régler temperature OU top_p, pas les deux.
- Agence de voyage : 0.2 pour les équipements d'hôtel, 0.7 pour un itinéraire créatif.

### Quand le prompt engineering suffit / ne suffit pas
✅ Ton, format, comportement, instructions de tâche, itération rapide, coût minimal
❌ Le modèle n'a PAS l'information (catalogue d'hôtels) → RAG
❌ Il ne garde pas un comportement malgré des instructions détaillées → fine-tuning

### Résultats observés — 01_prompt_patterns.py
- A. Zero-shot → phrases, catégories inventées/variables ("Demande de remboursement
  OU Réclamation") ; Few-shot → libellés EXACTS des exemples. Tokens in 22-25 → 86-89 (×3,5) :
  les exemples sont re-facturés à chaque appel.
- B. Persona courte + tâche factuelle courte → effet faible ("application" → "solution digitale").
- C. Format → sortie parsable, MAIS étoiles/prix viennent de la mémoire du modèle :
  le format donne une apparence d'exactitude à des données non vérifiées → besoin de RAG.
- D. Piège : `max_output_tokens` minimum = 16 (erreur 400 avec 5).

---

## 3. RAG — `02_rag_manual.py` (RAG fait main)
- Non ancré (ungrounded) : le modèle n'a que son entraînement → peut inventer.
- Ancré (grounded) : on lui fournit les vraies données comme contexte.

### Les 3 étapes
1. **Retrieve** : chercher les infos pertinentes dans une source de données
2. **Augment** : les ajouter au prompt comme contexte (souvent dans le message système)
3. **Generate** : le modèle répond à partir de ce contexte

### Embeddings et recherche vectorielle
- Embedding = représentation du texte en VECTEUR de nombres qui capture le SENS
  (créé par un modèle d'embedding, ex. text-embedding-3-small).
- Textes de sens proche → vecteurs proches, même sans mots communs.
- **Similarité cosinus** = angle entre 2 vecteurs ; proche de 1 = très similaire.

### Azure AI Search = composant "retrieve" des RAG dans Foundry
1. Ajouter les données (Blob Storage, Data Lake Gen2, OneLake, ou upload direct)
2. Créer un index avec un modèle d'embedding (index stocké dans Azure AI Search)
3. Interroger l'index : question → embedding → contenus les plus proches
| Recherche | Principe |
|---|---|
| Keyword (mots-clés) | Correspondance exacte des termes |
| Semantic | Modèles sémantiques, sens de la requête |
| Vector | Similarité entre embeddings |
| **Hybrid** | Keyword + semantic + vector → **RECOMMANDÉE pour la GenAI** |

### Quand utiliser le RAG
- Connaissances métier PRIVÉES (catalogue, politiques, base interne)
- Infos qui CHANGENT souvent (stocks, prix, actualité) → pas de ré-entraînement
- Exactitude factuelle essentielle
- Infos postérieures à la date de coupure du modèle
- Agents ayant besoin de beaucoup de connaissances sans gérer l'infra de recherche
  → **Foundry IQ** (base de connaissances managée)

### Mes 3 façons de faire du RAG
| Méthode | Qui fait quoi |
|---|---|
| RAG fait main (ce script) | Moi : embeddings, similarité, injection dans le prompt |
| file_search (module outils) | Azure : découpage, embeddings, vector store, recherche |
| Azure AI Search + Foundry | Index sur mesure, recherche hybride, sources multiples |

### Résultats observés — 02_rag_manual.py
- Embedding text-embedding-3-small = vecteur de 1536 dimensions.
- Cosinus : même sens / mots différents = 0.711 ; sujet sans rapport = 0.158.
- SANS grounding → "Martinhal Lisbon Chiado" : hôtel réel mais ABSENT du catalogue
  de l'agence + prix "indicatif" non sourcé → inutilisable pour le métier.
- AVEC grounding → "Hôtel Azur Belém, 4★, chambres familiales, 145 €/nuit" ✅ exact.
- ⚠️ Limite 1 — scores serrés : Kids Resort 0.619 vs Casa Alfama (ADULTES SEULEMENT) 0.615
  → le vecteur capte "Lisbonne" plus que "familial".
  Solutions : recherche HYBRIDE, RERANKER (ex. Cohere-rerank), FILTRES sur champs
  structurés (Azure AI Search).
- ⚠️ Limite 2 — top-2 fourni mais 1 seul hôtel cité → grounding = exactitude,
  PAS exhaustivité. → instruction "liste toutes les options" + évaluateur
  Response completeness.

---

## 4. Fine-tuning — `03_validate_finetune_data.py`
Quand le modèle IGNORE ou suit de façon INCONSTANTE les instructions, malgré un
system message détaillé et du few-shot → envisager le fine-tuning.
- Définition : ré-entraîner un modèle pré-entraîné sur un PETIT dataset spécifique
  → ajuste ses POIDS internes ("spécialiser un généraliste").
- **LoRA (Low-Rank Adaptation)** : ne met à jour qu'un petit sous-ensemble de
  paramètres → plus rapide et moins cher, qualité conservée.
- Avantage vs entraîner de zéro : moins de temps, de calcul et de données.

### Quand fine-tuner
| Cas | Exemple |
|---|---|
| Style / ton constant | Voix de marque chaleureuse, paragraphes courts |
| Format de sortie fiable | JSON selon un schéma, quand le few-shot ne suffit pas |
| Raccourcir les prompts | Remplacer un long system message + exemples (coût, latence) |
| **Distillation** | Transférer la qualité d'un GROS modèle vers un PETIT (sorties du gros = données d'entraînement) |
| Appel d'outils | Meilleur choix d'outil et génération de paramètres |
⚠️ TOUJOURS mesurer d'abord une baseline (évaluation du modèle standard),
   sinon impossible de savoir si le fine-tuning améliore ou dégrade.

### Types de fine-tuning
| Type | Données | Usage |
|---|---|---|
| **SFT** (Supervised) | Paires prompt → réponse | Tâches bien définies, format/style |
| **RFT** (Reinforcement) | Un "grader" qui note et récompense | Tâches complexes, nombreuses solutions, raisonnement |
| **DPO** (Direct Preference Optimization) | Paires réponse PRÉFÉRÉE / NON préférée | Alignement sur des préférences humaines, moins de calcul que le RL |
- Combinables : SFT d'abord, puis DPO pour affiner.

### Données d'entraînement (JSONL)
- 1 objet JSON par ligne : `{"messages": [system, user, assistant]}`
- Le message `assistant` = la CIBLE que le modèle apprend à reproduire.
- Même system message dans tous les exemples ET le même en production
  (system message vide → modèle moins précis).
- Exemples de qualité, représentatifs, couvrant tous les scénarios.
- **Au moins des centaines d'exemples** (le lab Microsoft n'en a que 9 → démo).

### Défis
| Défi | Détail |
|---|---|
| Coûts | Entraînement + **hébergement facturé à l'heure** du modèle personnalisé |
| Qualité des données | Mauvaises données → surapprentissage, sous-apprentissage, biais |
| Maintenance | Ré-entraîner quand les données ou le modèle de base changent |
| Expérimentation | Hyperparamètres : epochs, batch size, learning rate |
| Dérive | Trop spécialisé → moins bon hors de son domaine |

### Piège d'examen
- Le fine-tuning NE SERT PAS à ajouter des CONNAISSANCES qui changent
  (prix, catalogue, actualité) → c'est le rôle du RAG.
- Fine-tuning = COMPORTEMENT (ton, format, style) ; RAG = CONNAISSANCES.

---


## 5. Comparer et combiner les stratégies (⭐ CŒUR DE L'EXAMEN)

### Les 2 axes
```
   Optimiser le MODÈLE (comportement : ton, format, style)
        ▲
        │  Fine-tuning           Fine-tuning + RAG
        │
        │  Prompt engineering    RAG
        │  (socle, départ)
        └──────────────────────────────►
           Optimiser le CONTEXTE (connaissances : exactitude, données)
```
- Axe CONTEXTE → RAG : le modèle n'a pas les connaissances (exactitude).
- Axe MODÈLE → Fine-tuning : le modèle ne garde pas le format/ton (constance).
- Prompt engineering = la base sur laquelle les deux reposent.

### Comparaison
| Stratégie | Temps | Complexité | Coût | Idéal pour |
|---|---|---|---|---|
| Prompt engineering | Faible | Faible | Faible (tokens) | Ton, format, comportement, itération rapide |
| RAG | Moyen | Moyenne | Moyen (recherche + stockage + tokens) | Exactitude, données métier, données qui changent |
| Fine-tuning | Élevé | Élevée | Élevé (calcul + hébergement + tokens) | Constance de comportement, style, prompts plus courts, distillation |

### Limites
- Prompt : prompts longs = plus de tokens ; instructions complexes pas toujours suivies ;
  n'apporte AUCUNE info absente de l'entraînement.
- RAG : service de recherche + index à maintenir + embeddings ; qualité = qualité de
  l'index et du découpage (chunking). (Vu : Casa Alfama "adultes" à 0.615 !)
- Fine-tuning : plus gros investissement initial ; ré-entraînement quand le modèle de
  base ou les besoins changent. Mais peut RÉDUIRE le coût par requête (prompts courts).

### Combinaisons
| Combinaison | Qui fait quoi | Exemple agence |
|---|---|---|
| Prompt + RAG (la plus courante) | Prompt = COMMENT agir ; RAG = QUOI savoir | Rôle de conseiller + format ; RAG = hôtels réels et prix |
| Prompt + Fine-tuning | FT = comportement de base ; prompt = consignes de session | Voix de marque ; prompt = "mettre en avant la promo d'hiver" |
| RAG + Fine-tuning | FT = style fiable ; RAG = données à jour | Ton + format structuré ; tarifs et disponibilités à jour |
| Les 3 | FT = style/format ; RAG = connaissances ; prompt = consignes + garde-fous | Applications les plus exigeantes |

### Cadre de décision (dans cet ordre !)
1. Prompt engineering d'abord (system message, few-shot, paramètres) → évaluer
2. + RAG si l'EXACTITUDE compte (données spécifiques, actuelles, privées) → Azure AI Search
3. + Fine-tuning si la CONSTANCE compte (style/format non tenus malgré des prompts détaillés)
4. Combiner selon le besoin — toutes les apps n'ont pas besoin des trois.

### Scénarios d'examen → réponse
| Scénario | Réponse |
|---|---|
| Le modèle invente des prix / ne connaît pas nos produits | RAG |
| Les prix changent chaque jour | RAG (pas de ré-entraînement) |
| Événements après la date de coupure du modèle | RAG (ou web_search) |
| Le JSON n'est pas toujours conforme malgré few-shot + instructions | Fine-tuning |
| System message de 3 000 tokens trop coûteux à chaque requête | Fine-tuning (raccourcir les prompts) |
| Obtenir la qualité d'un gros modèle avec un petit moins cher | Fine-tuning (distillation) |
| Changer le ton rapidement, sans budget | Prompt engineering |
| Première chose à faire pour améliorer les réponses | Prompt engineering + mesurer une baseline |
| Apprendre au modèle notre catalogue par fine-tuning ? | NON → RAG |

### Mon job de fine-tuning (17/11/2026)
- Job ftjob-4edac519… : gpt-4.1-mini-2025-04-14, SFT, 10 exemples, seed 42,
  learning rate multiplier 2, déploiement auto Developer → ACCEPTÉ sur compte d'essai.
- Statuts : Queued → Running → Succeeded → déploiement.
- Onglets : Monitor (train loss ↓, mean token accuracy ↑), Logs, Checkpoints
  (1 modèle par epoch → revenir à un checkpoint si surapprentissage), Deployments.
- Baseline (gpt-4.1-mini de base) : 3/5 finissent par une question,
  3/5 avec mots interdits (Q2 cite trattorias/osterias malgré la règle), 1155 tokens.

### Résultat de l'entraînement (job crisp-frost-m19a)
- Completed en 55 min ; 16 000 tokens d'entraînement facturés.
- Hyperparamètres choisis par Azure : 10 epochs, batch size 1, LR multiplier 2
  → 10 exemples × 10 epochs = 100 steps.
- Loss 3 → 0 (vers le step 40) ; token accuracy → 1 (100 %).
- ⚠️ Loss = 0 / accuracy = 1 = SURAPPRENTISSAGE probable : le modèle a appris
  les 10 réponses PAR CŒUR. Le vrai test = généralisation sur des questions inédites.
- Sans fichier de VALIDATION → impossible de détecter le surapprentissage
  (il faut la courbe de loss de validation : si elle REMONTE alors que la loss
  d'entraînement baisse → surapprentissage → choisir un checkpoint antérieur).
- Checkpoints disponibles : steps 80, 90, 100 (déployables individuellement).
- Remèdes : plus d'exemples (centaines), moins d'epochs, fichier de validation.
- Déploiement auto : "-2025-04-14-ft-…-crisp-frost-m19a" (Developer, Succeeded).

### Comparaison base vs fine-tuné (5 questions inédites sur Rome)
| Mesure | Base gpt-4.1-mini | Fine-tuné | Évolution |
|---|---|---|---|
| Finit par une question | 3/5 | 4/5 | ↑ |
| Mots interdits (restaurants…) | 3/5 | 1/5 | ↓ |
| Tokens de sortie | 1155 | 336 | −71 % |
✅ Ton enjoué appris ("Ah, the eternal city!", "Get ready to indulge…").
✅ Format court + question finale, sans longues listes.
✅ Généralisation : style appliqué à des questions inédites malgré loss = 0.
✅ Réponses 3,4× plus courtes → moins de coût et de latence.
❌ Q2 recommande encore "trattorias et osterias" malgré la règle :
   le modèle apprend ce que MONTRENT les données. Aucun des 10 exemples ne
   montre un refus → la règle n'est pas apprise.
   → Ajouter des exemples de refus/redirection dans le dataset.
LEÇON : fine-tuning = excellent pour le STYLE ; pour une RÈGLE, il faut des
exemples qui l'illustrent (+ garde-fous et évaluation en complément).
Mesure perso naïve : "finit par ?" strict, "restaurant" détecté hors contexte
→ en vrai, évaluation Foundry avec un modèle juge.

✅ Lab fine-tuning terminé le 17/11/2026
