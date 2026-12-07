# Exercice : Create a generative AI app that uses tools (Margie's Travel)

## Nouveautés par rapport aux scripts du module
- Outils ajoutables dans le **playground** (section Tools > Add) sans code.
- Upload de PLUSIEURS fichiers en un lot :
  `client.vector_stores.file_batches.upload_and_poll(vector_store_id=..., files=[...])`
  → `batch.file_counts.completed` (6 brochures PDF indexées)
- **Deux outils combinés** (file_search + web_search) : le modèle choisit lequel utiliser.
- Ajout perso : nettoyage du vector store dans un `finally` (l'exercice l'oublie).

## Résultats observés
| Question | Outils utilisés | Tokens in | Remarque |
|---|---|---|---|
| San Francisco le mois prochain | file_search + web_search | 7524 | ⚠️ a répondu NOVEMBRE alors qu'on est le 16/11 → ne connaît pas la date du jour |
| Hôtels Margie's Travel là-bas | file_search | 4102 | "là-bas" résolu par le contexte ; pas de recherche web inutile |
| Destinations + météo ACTUELLE | file_search seulement | 4295 | ⚠️ n'a PAS cherché la météo sur le web → moyennes de la brochure |

## Leçons
1. **Le modèle ne connaît pas la date du jour** → l'injecter dans les instructions :
   `INSTRUCTIONS = f"Nous sommes le {date.today():%d/%m/%Y}. ..."`
2. **Le choix des outils par le modèle n'est PAS garanti** :
   - instructions plus directives ("pour la météo, utilise TOUJOURS la recherche web")
   - paramètre `tool_choice` :
     - `"auto"` (défaut) : le modèle décide
     - `"required"` : au moins un outil obligatoire
     - `"none"` : aucun outil
     - `{"type": "web_search"}` : outil précis imposé
3. Plusieurs outils = le modèle peut les ENCHAÎNER dans une même réponse
   (Q1 : brochures d'abord, puis web) → tokens en forte hausse.

## Après corrections (date injectée + instruction directive)
| Question | Avant | Après |
|---|---|---|
| SF le mois prochain | NOVEMBRE (faux) | DÉCEMBRE ✅ (Nutcracker, Let's Glow SF 4-13/12, SantaCon…) |
| Destinations + météo actuelle | file_search seul → moyennes de brochure | file_search + web_search ✅ → Dubai ~30°C, ciel dégagé |
- Tokens Q3 : 10 513 (record) → 2 outils enchaînés = brochures + pages web dans le contexte.
- Conclusion : 2 lignes d'instructions (date du jour + "utilise TOUJOURS la recherche web
  pour la météo") ont corrigé les 2 problèmes. Les instructions sont le 1er levier ;
  `tool_choice` est le levier "dur" quand il faut une garantie.

✅ Exercice terminé le 16/11/2026
