# Module 5 — Speech agent avec Azure Speech MCP server
- Même schéma que Language MCP (module 2), mais outils STT + TTS
- Audio entrée/sortie via Azure Blob Storage (l'agent manipule des URL, pas des fichiers)
- Accès blob : SAS ou rôle Entra (Storage Blob Data Contributor)
- Client Python : agent_reference + responses.create (comme module 2)
- MCP = découverte dynamique des outils : l'agent liste les tools et choisit selon la demande

## Unité 1 — Intro
- SDK/REST = le code choisit l'opération ; MCP = l'agent choisit (STT ou TTS) selon la demande en langage naturel
- Une seule connexion d'outil pour transcription + synthèse
- Scénario : appels support → transcription pour analyse + réponses audio
- Azure Speech MCP server = PUBLIC PREVIEW

## Unité 2 — Speech MCP server
- MCP : Host (Foundry) / Client (dans le host) / Server (expose tools, resources, prompts)
- Découverte dynamique : l'agent liste les tools au runtime ; modifier le serveur ≠ modifier l'agent
- Tools : Recognize (STT : WAV/MP3/OGG/FLAC/MP4/M4A/AAC, langue, phrase hints, profanity, simple/detailed)
           Synthesize (TTS : voix neurales ex. en-US-JennyNeural, sortie WAV/MP3 → LIEN blob)
- L'agent choisit l'outil seul (pas de routage codé)
- Stockage : TTS écrit dans Blob ; STT lit URL publique ou Blob via SAS
- Prérequis : région supportée, Contributor/Owner sur RG, Storage Blob Data Contributor, SAS conteneur r+w+a+c+l
- Auth du serveur = CLÉ ressource + SAS URL → secrets : expiry court, 1 conteneur, jamais dans code/prompt/chat, rotation

## Unité 3 — Connecter et utiliser
1. Storage : compte + rôle Storage Blob Data Contributor + conteneur "files" + SAS (r,a,c,w,l, expiry court)
2. Modèle déployé (gpt-4.1) 3. Agent + instructions 4. Tools > Add > Catalog > Azure Speech MCP Server
   Champs : Foundry resource name (NOM seul) | Bearer (Ocp-Apim-Subscription-Key) = clé | X-Blob-Container-Url = SAS
5. Playground : 1er appel → approbation (Always approve possible)
   TTS → lien vers blob ; STT → URL publique ou SAS
- Options dans le prompt : voix (en-GB-SoniaNeural), langue (es-ES), phrase hints, profanity (masked/removed/raw)
- Client : AIProjectClient → get_openai_client() → responses.create(extra_body={"agent_reference":{"name":..,"type":"agent_reference"}}) → output_text
- En code : MCPTool(server_label="azure-speech", server_url="https://{res}.cognitiveservices.azure.com/speech/mcp", require_approval="always"|"never")
- URLs MCP : Language = /language/mcp ; Speech = /speech/mcp
- Playground OK : TTS → text_to_speech(text, isSsml, language, voiceName) → lien SAS tts/xxx.mp3 dans "files"
                  STT → speech_to_text(audioUrl, language, phrases, format=simple|detailed, profanity=Masked|Removed|Raw)
- Incident : SAS de la connexion signée avec l'ancienne key1 (révoquée) → "access permissions" → nouvelle SAS + edit connexion
- Le lien TTS contient la SAS → ne pas le partager ; supprimer le storage à la fin révoque tout
- Client OK : mcp_list_tools à chaque requête (découverte dynamique) → mcp_call text_to_speech / speech_to_text
- Aucun routage codé côté client : l'agent choisit l'outil
- Nettoyage : storage ai103speech14630 supprimé (révoque toutes les SAS) ; connexion azure-speech-mcp à supprimer
