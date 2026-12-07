# Parcours 4 — Module 3 : Speech-capable generative AI application

## Vue d'ensemble
- Transcrire (speech-to-text) : audio → modèle génératif → texte
- Synthétiser (text-to-speech) : texte → modèle génératif → audio
- Modèles génératifs audio déployés dans Foundry, appelés comme les autres modèles (API OpenAI)
- À distinguer d'Azure AI Speech (module 4) : service spécialisé, SSML, voix neuronales
  (déjà utilisé pour la voix off de la démo ContosoPay)

## Introduction
- Cas d'usage : documenter appels/réunions, sous-titres de vidéos, accessibilité (lecture à voix haute),
  assistants mains libres (lire e-mails / messages)
- Lien démo ContosoPay : sous-titres faits depuis le script ; un modèle de transcription les ferait depuis l'audio seul

## Unité 2 — Choose a speech-capable model
- Portail : Discover → Models → recherche "speech" / filtre Inference tasks (Speech to text, Text to speech)
- Audio → texte : gpt-4o-transcribe (qualité), gpt-4o-mini-transcribe (rapide, moins cher),
  gpt-4o-transcribe-diarize (diarisation = qui parle quand)
- Texte → audio : gpt-4o-mini-tts (pilotable par instructions : ton, émotion), tts (vitesse), tts-hd (qualité)
- Choix : réunion multi-intervenants → diarize ; volume/coût → mini-transcribe ; ton contrôlé → gpt-4o-mini-tts ;
  contrôle fin SSML / prononciation → Azure AI Speech (module 4)

## Unité 3 — Transcribe speech
- Modèles : gpt-4o-transcribe, gpt-4o-mini-transcribe, gpt-4o-transcribe-diarize ; disponibilité variable selon la région
- Client : AzureOpenAI (SDK openai) → azure_endpoint, api_key (ou azure_ad_token_provider en prod), api_version
- client.audio.transcriptions.create(model=<DÉPLOIEMENT>, file=open("x.mp3","rb"), response_format="text"|"json")
- Limite pratique ~25 Mo par fichier → découper, ou Azure AI Speech (transcription par lots) pour les longs audios

## Unité 4 — Synthesize speech
- Modèles : gpt-4o-tts, gpt-4o-mini-tts ; disponibilité variable selon la région
- client.audio.speech.with_streaming_response.create(model, voice="alloy", input="...", instructions="ton...")
  → response.stream_to_file("out.wav")
- voice = voix prédéfinie (alloy, ash, coral, echo, nova, onyx, sage, shimmer...)
- instructions = ton / émotion / rythme en langage naturel (nouveauté des modèles génératifs)
- vs Azure AI Speech : SSML = contrôle exact (débit, pauses, prononciation), centaines de voix neuronales
  → démo ContosoPay synchronisée au curseur = Azure AI Speech ; ton chaleureux simple = modèle génératif

## Exercice — Use speech-capable generative AI models
- Disponibilité par région : Sweden Central a gpt-4o-mini-transcribe mais PAS gpt-4o-mini-tts
  → vérifier avec : az cognitiveservices account list-models -n <ressource> -g <rg>
- Transcription : déployée dans ai103-samir-resource (GlobalStandard, version 2025-12-15)
- Synthèse : nouvelle ressource AIServices ai103-samir-tts-eus2 en East US 2 (sans projet)
- Client : AzureOpenAI(azure_endpoint="https://<ressource>.openai.azure.com/",
          azure_ad_token_provider=get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default"))
- Endpoint .openai.azure.com (pas l'URL du projet, pas /openai/v1/)
- Rôle Entra requis pour APPELER un modèle : "Cognitive Services OpenAI User" (Owner = gérer, pas utiliser)
  → propagation jusqu'à ~5 min
- VM sans haut-parleur : lecture audio dans un try ; écoute après scp vers Windows
