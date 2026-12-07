# Module : Développer des apps d'IA générative qui utilisent des outils
Domaine AI-103 : Implement generative AI and agentic solutions (30-35 %)
Compétences visées : "tool-augmented flows", "integrate agent tools"

---

## 1. Qu'est-ce qu'un outil ?
- Un outil donne au modèle une capacité qu'il n'a pas seul : calculer, chercher
  sur le web, chercher dans des documents, appeler ton code.
- Se déclare dans `responses.create(..., tools=[ {...}, {...} ])` (liste JSON).
- Il faut un modèle compatible avec l'appel d'outils (vérifier dans le catalogue Foundry).
- **Par défaut, le modèle décide seul** s'il utilise un outil et lequel, d'après le prompt.
  → On guide ce choix avec les `instructions` (et des règles de sélection d'outils).

### Les 4 outils du module
| Outil | Rôle | Exécuté où ? |
|---|---|---|
| `code_interpreter` | Écrire et exécuter du Python (calculs, données, fichiers) | Côté Azure (bac à sable) |
| `web_search` | Chercher sur Internet (infos récentes) | Côté Azure |
| `file_search` | Chercher dans TES fichiers (index vectoriel) | Côté Azure |
| `function` | Appeler une fonction de TON code | Côté TON application |

→ Outils intégrés (built-in) = exécutés par la plateforme, 1 appel API.
→ `function` = le modèle DEMANDE, ton code EXÉCUTE, puis 2e appel API.

---

## 2. code_interpreter — `01_code_interpreter.py`
```python
tools=[{"type": "code_interpreter", "container": {"type": "auto"}}]
```
- Le modèle écrit du Python, l'exécute dans un **bac à sable** Azure, voit le résultat
  (et les erreurs, qu'il peut corriger tout seul), puis répond.
- "Du penseur au faiseur" : résultat CALCULÉ, pas deviné.
- `container: auto` → Azure crée le conteneur automatiquement.
- Le code exécuté est visible dans `response.output` → élément `code_interpreter_call` (`.code`).

### Déroulé
1. Requête avec code_interpreter dans `tools`
2. Le modèle décide si du code est nécessaire
3. Il génère le code Python
4. Exécution dans le bac à sable (pandas, numpy, math, matplotlib préinstallés)
5. Le modèle reçoit la sortie et l'intègre dans sa réponse

### Cas d'usage
Analyse de données (CSV → statistiques), maths et simulations, conversion de formats
(CSV ↔ JSON), prototypage d'algorithmes, gestion de fichiers (upload/download).

### Bonnes pratiques
- Être précis sur le format des données et la sortie attendue
- Dans les instructions, parler de l'**outil "python"** (nom utilisé en interne par les modèles)
- Toujours valider le code généré avant usage en production
- Surveiller les coûts : tokens + facturation par session de conteneur

### Limites
- **Pas d'accès réseau** dans le bac à sable
- Certaines bibliothèques indisponibles
- Délais d'expiration (timeouts) pour les traitements longs
- Mémoire limitée → découper les gros jeux de données

### Résultat observé
Question : 987654321 × 123456789 + racine carrée
- Réponse : 121932631112635269, racine ≈ 349188532.33 → CALCULÉ, pas deviné
- response.output = [ code_interpreter_call (le code Python), message (la réponse) ]
- Code généré : produit = 987654321 * 123456789 ; math.sqrt(produit)
- 1 seul appel API : tout est exécuté côté Azure (≠ function)
- Tokens : 301 in / 109 out → définition de l'outil + code + résultat ajoutés
  au contexte = coût caché des outils

---

## 3. web_search — `02_web_search.py`
```python
tools=[{"type": "web_search"}]
```
- Le modèle cherche sur Internet AU MOMENT de la requête → infos récentes,
  absentes de ses données d'entraînement.
- Réponses **sourcées** (citations `url_citation` dans le message).
- Réduit le risque d'hallucination sur les faits récents.
- Le modèle décide seul quand chercher et quelle requête taper.

### Déroulé
1. Requête avec web_search dans `tools`
2. Le modèle évalue si des données récentes sont nécessaires
3. Il émet une ou plusieurs requêtes de recherche (`web_search_call`)
4. Les pages pertinentes sont sélectionnées et résumées
5. Réponse finale combinant les résultats (+ citations)

### Cas d'usage
Actualité, veille marché/prix/produits, suivi de réglementations, vérification de faits.

### Bonnes pratiques
- Poser les questions sensibles au temps clairement ("dernier", "actuel", dates)
- Demander des sources fiables / officielles quand l'exactitude compte
- Demander des réponses concises (moins de bruit)
- Vérifier soi-même les faits critiques
- Surveiller latence et tokens (la recherche les augmente)

### Limites
- Dépend de ce qui est public et indexé au moment de la requête
- Qualité des sources variable → relecture humaine parfois nécessaire
- Résultats qui changent dans le temps → réponses non reproductibles
- Restrictions possibles selon la région, la politique ou le réseau

### web_search vs file_search vs grounding
- web_search → sources PUBLIQUES d'Internet
- file_search → TES documents privés (index vectoriel)
- Les deux = du grounding : répondre à partir de sources plutôt que de mémoire.

### Résultat observé
Question : "Qu'est-ce que Microsoft Foundry ?"
- SANS outil (unité Responses) → HALLUCINATION : "programme d'accélération pour startups"
- AVEC web_search → CORRECT : "plateforme d'entreprise pour construire, exécuter et
  gouverner des applications et agents d'IA" + source officielle azure.microsoft.com
- response.output = [ web_search_call (requête : "Microsoft Foundry"), message (+ url_citation) ]
- Tokens : 5437 in / 164 out (vs 23 in sans outil → ×240 !)
  → le contenu des pages web est injecté dans le contexte
- Leçon : grounding = fiabilité + sources vérifiables, MAIS coût et latence en hausse
  (+ facturation de la recherche elle-même)

---

## 4. file_search — `03_file_search.py` (= RAG géré par Azure)
```python
vs = client.vector_stores.create(name="politique-frais")
client.vector_stores.files.upload_and_poll(vector_store_id=vs.id, file=open("doc.md","rb"))
response = client.responses.create(
    model=MODEL, input="...",
    tools=[{"type": "file_search", "vector_store_ids": [vs.id]}],
    include=["file_search_call.results"],   # voir les passages retrouvés (debug)
)
```
- Réponses ancrées dans TES documents privés (politiques RH, manuels, contrats…).
- Recherche **sémantique** (par le sens, pas seulement les mots-clés).
- Le **vector store** = index vectoriel géré (découpage en chunks + embeddings automatiques).
- `include=["file_search_call.results"]` → passages + scores (traçabilité, débogage).

### Déroulé
1. Préparer les fichiers → les charger dans un vector store
2. Requête avec file_search + vector_store_ids
3. Le modèle cherche les chunks pertinents (`file_search_call`, avec ses requêtes)
4. Les passages trouvés sont injectés dans le contexte
5. Réponse générée à partir de ces passages

### Cas d'usage
Q&A sur les politiques RH, assistants de support (guides internes), revue juridique
(clauses de contrats), synthèse de documentation technique.

### Bonnes pratiques
- Documents sources propres et à jour
- Questions ciblées (moins d'ambiguïté)
- Séparer les vector stores par domaine (RH, juridique, finance)
- Activer `include` en développement pour déboguer la récupération
- Validation humaine pour les décisions à enjeux

### Limites
- Qualité de réponse = qualité, couverture et découpage des documents
- Stores très gros ou multi-domaines → contexte moins ciblé
- Document mis à jour → ré-indexation nécessaire
- Stockage facturé tant que le vector store existe → supprimer après usage

### file_search vs Foundry IQ (examen !)
- file_search : idéal pour ancrer un modèle sur UN ensemble de documents.
- Agents d'entreprise accédant à BEAUCOUP de données sur PLUSIEURS sources
  → **Foundry IQ** (base de connaissances) avec un agent Foundry.
- Pour un RAG sur mesure (hybride, filtres, enrichissement) → **Azure AI Search**.

### Résultat observé
- Q taxi → "42 € par trajet, après 21h ou sans transport en commun" = valeurs
  INVENTÉES dans le doc → preuve que la réponse vient du document.
- Q salle de sport (absente du doc) → "la politique ne le mentionne pas" → AUCUNE invention.
  ≠ test sur une personne inconnue (sans document) où l'instruction "dis-le si tu ne
  sais pas" avait ÉCHOUÉ → le grounding rend le refus fiable.
- Query rewriting automatique : 3 requêtes générées pour la question taxi.
- Même passage (score 0.03) pour les 2 questions : document court → 1 seul chunk
  (découpage par défaut ~800 tokens). Gros documents → passages et scores variés.
- Tokens in ≈ 1560 (chunk injecté + définition de l'outil).
- Nettoyage dans un `finally` : vector store + fichier supprimés (stockage facturé).

### Résultat observé
- "Bonjour" → pas d'outil, réponse directe (le modèle choisit seul)
- "Quelle heure est-il ?" → function_call get_time (call_id=call_...) → ton code exécute
  → 2e appel → "Il est 20h27"
- "Quel jour de la semaine ?" → PAS d'outil (date déjà dans l'historique)
  → ⚠️ "vendredi 15 novembre 2026" → FAUX, c'était un DIMANCHE !
  Le modèle a CALCULÉ le jour de tête → hallucination.
Leçons :
- Un outil ne protège que pour ce qu'il RENVOIE ; ce que le modèle complète
  lui-même redevient risqué.
- Fonction qui renvoie toutes les infos utiles (strftime('%A %d %B %Y %H:%M'))
  + description précise de l'outil.

---

## 6. function AVEC paramètres — `05_function_params.py`
```python
TOOLS = [{
    "type": "function", "name": "get_plafond",
    "description": "Renvoie le plafond de remboursement...",
    "parameters": {                         # schéma JSON des arguments
        "type": "object",
        "properties": {
            "categorie": {"type": "string", "enum": ["taxi","dejeuner","diner","hotel"]},
            "ville": {"type": "string", "description": "ex. Paris, Lyon"},
        },
        "required": ["categorie", "ville"],
        "additionalProperties": False,
    },
    "strict": True,                         # respect exact du schéma
}]
args = json.loads(call.arguments)           # arguments = TEXTE JSON → dict
result = get_plafond(**args)                # + VALIDATION dans la fonction
```
- `parameters` = schéma JSON (types, `enum`, `required`, descriptions).
- `strict: True` → le modèle respecte exactement le schéma
  (impose `additionalProperties: False` et tous les champs dans `required`).
- `call.arguments` est une CHAÎNE JSON → `json.loads`.
- Toujours valider dans la fonction (catégorie inconnue → erreur claire en JSON).
- Renvoyer un résultat structuré (JSON) = plus facile à interpréter pour le modèle.

### Résultat observé
- "hôtel à Lyon" → get_plafond({'categorie':'hotel','ville':'Lyon'}) → 110 €
  → extraction des arguments depuis le langage naturel, enum respecté (sans accent).
- "Et à Paris ?" → catégorie "hotel" reprise du CONTEXTE → 160 €
- "location de vélo" → AUCUN appel (hors enum) → refus propre + propose les
  catégories valides → l'enum sert de contrat ET de documentation.
- Appels parallèles : plusieurs function_call dans UNE réponse → tout exécuter,
  puis UN seul 2e appel.
- Appels PARALLÈLES : "dîner + taxi à Marseille" → 2 function_call dans UNE réponse
  (diner → 38 €, taxi → 42 €) → 1 seul 2e appel → total 80 € (correct).
- ⚠️ La politique impose "taxi seulement après 21h" mais la fonction ne renvoie que
  le montant → le modèle ne mentionne pas la condition. Le modèle ne sait que ce
  que l'outil RENVOIE → concevoir des outils qui renvoient le contexte utile.

---

## 7. RÉSUMÉ DU MODULE (à relire avant l'examen)

### Mes tests côte à côte
| Outil | Test | Résultat | Tokens in |
|---|---|---|---|
| aucun | "Qu'est-ce que Foundry ?" | HALLUCINATION | 23 |
| code_interpreter | 987654321 × 123456789 | calcul exact | 301 |
| web_search | "Qu'est-ce que Foundry ?" | correct + source | 5437 |
| file_search | plafond taxi (doc fictif) | 42 € + refus si absent | ~1560 |
| function | heure / plafonds | exact, parallèle, contexte | faible |

### Quel outil pour quel besoin ? (questions d'examen)
| Besoin dans l'énoncé | Outil |
|---|---|
| Calcul précis, analyse de CSV, graphique, conversion de fichier | code_interpreter |
| Info récente / actualité / prix du jour | web_search |
| Répondre à partir de documents internes (PDF RH, manuels) | file_search |
| Accéder à une API / base de données interne, déclencher une action | function |
| Agent d'entreprise sur beaucoup de sources de données | Foundry IQ (+ agent Foundry) |
| RAG sur mesure (hybride, filtres, enrichissement) | Azure AI Search |

### À retenir absolument
- Outils intégrés (code_interpreter, web_search, file_search) → exécutés par Azure, 1 appel.
- function → le modèle DEMANDE, ton application EXÉCUTE, 2 appels, lien par call_id.
- Par défaut le modèle choisit seul l'outil → guider avec instructions + descriptions.
- Les outils ajoutent des tokens (définitions + résultats) et de la latence.
- Le modèle ne sait que ce que l'outil renvoie → ce qu'il complète seul = risque d'hallucination.
- Arguments de fonction : toujours VALIDER ; actions sensibles → autorisation humaine.

✅ Module terminé le 15/11/2026
