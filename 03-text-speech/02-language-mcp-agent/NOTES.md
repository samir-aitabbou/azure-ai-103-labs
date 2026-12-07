# Parcours 4 — Module 2 : Text analysis agent with the Azure Language MCP server

## Vue d'ensemble
- Module 1 : le code appelle Azure Language (le développeur choisit la fonction)
- Module 2 : un agent Foundry appelle Azure Language via un serveur MCP fourni par Microsoft
  (l'agent découvre les outils et choisit lequel utiliser)
- Révisions : MCPTool, connexion de projet, require_approval, Responses API + agent_reference
- Nouveau : serveur MCP géré par Microsoft (pas besoin d'écrire le serveur)

## Introduction
- Serveur MCP Azure Language = une seule connexion → l'agent choisit l'outil (langue, NER, PII) selon la demande
- Moins de code d'intégration ; nouveaux outils découverts sans redéploiement
- Limite : choix fait par le modèle → pour un traitement systématique (masquer tous les avis), SDK direct
- Statut : PRÉVERSION publique

## Unité 2 — Understand the Azure Language MCP server
- MCP : Host (app qui fait tourner l'agent : Foundry) / Client (gère les connexions) / Server (expose tools, resources, prompts)
- Découverte dynamique : l'agent lit le catalogue d'outils au runtime → outils ajoutés/retirés sans modifier l'agent
- 4 capacités : langue, NER, PII (masquage), Text Analytics for Health (diagnostics, médicaments, symptômes)
- Sentiment / résumé / phrases clés : dépréciés
- Sélection : demande → tâches → descriptions des outils → appel MCP → résultat → réponse ; plusieurs outils possibles par tour
- Endpoint distant : https://{ressource}.cognitiveservices.azure.com/language/mcp?api-version=2025-11-15-preview
  (domaine cognitiveservices.azure.com, PAS services.ai.azure.com)
  → https://ai103-samir-resource.cognitiveservices.azure.com/language/mcp?api-version=2025-11-15-preview
- Existe aussi en serveur local auto-hébergé

## Unité 3 — Connect and use the Language MCP server
- Portail : agent → Tools → Connect a tool → "Azure Language in Foundry Tools"
  (nom de ressource, auth par clé : Ocp-Apim-Subscription-Key = clé du projet) → Use in an agent
- Instructions : "Use the Azure Language tool to perform text analysis tasks"
- Playground : approbation au 1er appel (une fois / Always approve) ; panneau Logs = outils appelés + entrées/sorties
- Client : AIProjectClient(endpoint PROJET) → get_openai_client() → responses.create(extra_body={"agent_reference": ...})
- response.model_dump_json() → outils appelés (detect_language_from_text, extract_named_entities_from_text...)
- En code : MCPTool(server_label, server_url, require_approval, allowed_tools) → allowed_tools = moindre privilège
- 3 endpoints différents : agent = projet ; MCP = cognitiveservices.azure.com/language/mcp ; SDK = ressource
- Sentiment : le serveur MCP expose detect_sentiment_from_text (capacité dépréciée côté SDK, mais outil disponible)

## Exercice — playground
- Outil créé : connexion "azure-language" (paramètre foundry-resource-name = ai103-samir-resource, clé dans Ocp-Apim-Subscription-Key)
  piège : l'URL est construite depuis le PARAMÈTRE, non modifiable après création → supprimer et recréer
- Test PII : l'agent appelle redact_pii_from_text avec des catégories qu'IL choisit (Person, Date, Age, Location)
  → échec, puis plan B : extract_named_entities_from_text + masquage écrit par le LLM lui-même
- Leçon : l'agent se rattrape, mais le masquage du LLM est incohérent (âges supprimés au lieu de masqués)
  → traitement garanti des PII = SDK direct (redacted_text) ; agent = demandes libres
- Améliorer : allowed_tools, instructions précises, auto-approve configuré par outil

## Exercice — client Python (exercise/text-agent.py)
- AIProjectClient(endpoint PROJET) → get_openai_client() → responses.create(agent_reference Text-Analysis-Agent)
- Auto-approve configuré sur l'outil → réponse directe sans demande d'approbation
- Catalogue découvert (mcp_list_tools) : 11 outils — detect_language, extract_named_entities, redact_pii (texte + document),
  extract_healthcare_entities, detect_sentiment, summarize_text, extract_key_phrases, detect_intent,
  get_answers_from_text, get_answers_from_knowledge_base
- Prompt "entités + dates + positif/négatif" → 2 appels : extract_named_entities_from_text + detect_sentiment_from_text
- Résultat : Paris (lieu), July (date), Margie's Travel (organisation), sentiment positif
- Attention : "July 2026 or 2027" = déduction du modèle → vérifier les appels d'outils, pas seulement la réponse
