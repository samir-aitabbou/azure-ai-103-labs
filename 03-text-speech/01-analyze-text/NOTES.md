# Parcours 4 — Module 1 : Analyze text with Azure Language

## Introduction
- Azure Language (Foundry Tools) = API d'analyse de texte prête à l'emploi, sans entraînement
- SDK Python : azure-ai-textanalytics (existe aussi en .NET et JavaScript)
- Tâches : langue, sentiment, phrases clés, entités, entités liées, PII
- Choix examen : service spécialisé (fiable, peu cher, rapide) vs LLM (flexible, plus cher)

## Unité 2 — Azure Language in Foundry Tools
- 3 fonctions principales : détection de langue, NER (entités nommées), PII (détection + masquage)
- Sentiment, résumé, phrases clés : DÉPRÉCIÉS (gardés pour l'existant) → nouveau projet = LLM
- Ressource : une ressource Foundry suffit (Language en fait partie)
- Endpoint = celui de la RESSOURCE, pas du projet :
    projet    : https://ai103-samir-resource.services.ai.azure.com/api/projects/ai103-chat-app
    ressource : https://ai103-samir-resource.services.ai.azure.com
- Clés projet = clés ressource
- Auth : AzureKeyCredential (clé, pour tester) ou DefaultAzureCredential (Entra ID, recommandé en prod)
- SDK : pip install azure-ai-textanalytics (+ azure-identity) → TextAnalyticsClient(endpoint, credential)
- Limites : document < 5 120 caractères ; 1 000 documents max par appel ; chaque document = id unique + text
- Cas d'usage : trier des contenus de langue inconnue ; chat qui répond dans la langue de l'utilisateur

## Unité 4 — Extract entities (NER)
- client.recognize_entities(documents=[...]) → doc.entities
- Chaque entité : text, category, subcategory, confidence_score, offset/length (position dans le texte)
- Catégories : Person, PersonType (fonction : CEO), Location, Organization, DateTime, Address, Email, URL, Quantity...
- Exemple : "Satya Nadella" = Person ; "CEO" = PersonType ; "Microsoft" = Organization
- Limite : catégories générales seulement → formats métier (INV-2026-0411, C-1002) = Custom NER (entraîné) ou regex

## Unité 5 — Extract PII
- client.recognize_pii_entities(documents=[...], language="en")
- Un seul appel → doc.entities (text, category, confidence_score) + doc.redacted_text (masqué par *)
- Catégories : Person, Organization, Email, PhoneNumber, Address, USSocialSecurityNumber, CreditCardNumber,
  DateTime, mots de passe, PIN, codes postaux, + catégories par pays
- Seuil de confiance optionnel : bas = masque plus (prudent), haut = masque moins (risque de fuite)
- NER = classer les entités ; PII = trouver les données SENSIBLES et les masquer
- Lien ContosoPay : pii.py (regex) ne trouve pas les noms → combiner regex (formats fixes) + service PII

## Exercice — Analyze text (avis d'hôtels)
- Code : exercise/text-analysis.py ; venv partagé du parcours 4 : ~/azureAi/venv-lang
- Endpoint de la RESSOURCE dans .env ; auth Entra ID (DefaultAzureCredential, sans identité managée sur la VM)
- Un appel par avis et par fonction : detect_language, recognize_entities, recognize_pii_entities (+ redacted_text)
- [0] car la réponse est toujours une liste de documents

## Résumé du module (validé)
- Azure Language = API d'analyse de texte dans la ressource Foundry, sans entraînement
- 3 fonctions actuelles : langue, NER, PII ; sentiment / résumé / phrases clés = dépréciés
- Limites : document < 5 120 caractères, 1 000 documents max par appel
- Entra ID + RBAC recommandé en production ; clé seulement pour tester
