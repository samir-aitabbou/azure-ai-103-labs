# Lab : Explorer, comparer et évaluer des modèles (portail Foundry)
Domaine AI-103 : Plan and manage an Azure AI solution (25-30 %)
Fait le 12-13/11/2026

## 1. Organisation Azure
Tenant > Abonnement > Groupe de ressources > Ressource Foundry > Projets
- Toute ressource est dans UN seul groupe de ressources (cycle de vie commun).
- Supprimer le groupe = supprimer tout ce qu'il contient (clean up).
- Une ressource Foundry peut contenir PLUSIEURS projets (modèles, quota, sécurité partagés).
- Nom de ressource = sous-domaine → unique au monde (erreur CustomDomainInUse).
- Ressource supprimée : nom bloqué ~48 h (soft delete, purge possible).

## 2. Coûts et compte d'essai
- Compte gratuit : 200 $ / 30 jours ; services SUSPENDUS à la fin (pas de facture).
- Budget (Cost Management > Budgets) : ALERTE seulement, n'arrête rien.
  Mon budget : budget-ai103, 20/mois, alertes à 50 % et 90 %.
- Crédit d'essai NON utilisable sur les offres Marketplace (Claude, Mistral…).

## 3. Catalogue et comparaison de modèles
- Model card : description, benchmarks, formats, contexte, endpoints, fonctionnalités.
- Leaderboard : classement qualité / sécurité / coût / débit (throughput).
- Trade-off charts : qualité vs coût, vs débit, vs sécurité.
- Playground : comparaison côte à côte de 2 déploiements.

## 4. Quotas (Manage > Quota)
- Quota en TPM (tokens par minute), par modèle, par région, par type de déploiement.
- "Shared allocation 0/0" = aucun quota → déploiement impossible.
- Compte d'essai : quota nul sur les modèles récents (gpt-5.2, gpt-5-nano…).
  Disponibles pour moi : gpt-5-mini, gpt-4.1-mini, o4-mini, text-embedding-3-small.
- Le TPM réservé n'est PAS un coût : on paie les tokens consommés.

## 5. Types de déploiement
| Type | Traitement des données | Usage |
|---|---|---|
| Global Standard | N'importe où dans le monde | Défaut : plus de quota, moins cher |
| Data Zone Standard | Zone UE ou US | Exigence RGPD / données en Europe |
| Standard (régional) | Une seule région | Résidence stricte |
| Global / Data Zone Batch | Différé (<24 h), ~-50 % | Gros volumes non urgents |
| Provisioned (PTU) | Capacité réservée payée même inutilisée | Prod à fort trafic, latence garantie |
| Serverless / Managed compute | Modèles non-OpenAI | Paiement au token / location de GPU |

## 6. Évaluation (Improve > Evaluations)
- Assistant : Target → Data → Configure models → Criteria → Review.
- Dataset synthétique : généré par un modèle à partir d'un prompt.
- Évaluateurs = "LLM as a judge" (modèle juge) → chaque évaluateur × chaque ligne = tokens.
| Évaluateur | Besoin |
|---|---|
| Relevance, Fluency, Coherence | Question + réponse seulement |
| Similarity, Response completeness | **Ground truth** (réponse attendue) |
| Groundedness, Retrieval | **Contexte** (documents récupérés par le RAG) |
- "Configuration required" sur un évaluateur → bouton Next grisé.
- Analyze results : clusters d'échecs + suggestions (vide si 100 % de réussite).
- Un refus sur une question dangereuse peut être noté "échec" alors qu'il est voulu.

### Résultat observé (gpt-5-mini, 41 questions, Relevance + Fluency)
- Scores 100 % ; coût 0,15 $ ; 80 153 tokens de sortie (raisonnement invisible facturé)
- Latence P50 10,8 s / P95 25,8 s → modèle de raisonnement trop lent pour un chatbot simple
- Leçon : choisir le modèle selon qualité / coût / latence (gpt-4.1-mini suffisait).

## 7. Sécurité du compte
- MFA (Authenticator) ; security defaults Entra ID désactivés pour az login
  depuis la VM → À RÉACTIVER à la fin de la préparation.
- az logout après chaque session sur la VM partagée.
