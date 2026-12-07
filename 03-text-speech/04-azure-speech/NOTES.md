# Parcours 4 — Module 4 : Speech-enabled apps with Azure Speech in Foundry Tools

## Vue d'ensemble
- Azure Speech = service spécialisé (pas un modèle génératif), inclus dans la ressource Foundry
- SDK : azure-cognitiveservices-speech → SpeechConfig + AudioConfig + SpeechRecognizer / SpeechSynthesizer
- Déjà pratiqué : synthèse via l'API REST + SSML pour la voix off ContosoPay (make_narration.py)
- vs module 3 : instructions en langage naturel (génératif) vs SSML (contrôle exact, centaines de voix)

## Introduction
- 4 API Azure Speech : Speech to text (reconnaissance), Text to speech (synthèse),
  Speech Translation (traduire la parole → module 7), Voice Live (agents vocaux temps réel → module 6)
- Ce module : reconnaissance + synthèse
- SDK : Python azure-cognitiveservices-speech, .NET Microsoft.CognitiveServices.Speech,
  JavaScript microsoft-cognitiveservices-speech-sdk, Java client-sdk — même modèle partout

## Unité 2 — Azure Speech in Foundry Tools
- Speech inclus dans la ressource Foundry (pas de ressource séparée) ; REST (JSON) ou SDK
- Cas d'usage : transcrire appels/réunions, assistant qui lit messages/e-mails
- SpeechConfig = objet de départ (connexion) → sert à créer SpeechRecognizer / SpeechSynthesizer
- SpeechConfig(subscription=<clé>, endpoint=<endpoint RESSOURCE>) → https://ai103-samir-resource.services.ai.azure.com
- SDK Python < 1.48.2 : region= obligatoire ; depuis : endpoint OU region
- Erreur du cours : "Azure Language APIs" dans cette unité = Azure SPEECH

## Unité 3 — Speech to text
- Modèle : SpeechConfig + AudioConfig (micro par défaut ou filename=) → SpeechRecognizer → recognize_once_async().get()
- Résultat : reason, text, duration, offset (ticks de 100 ns), result_id, properties
- reason : RecognizedSpeech (OK → text) / NoMatch (audio lu, aucune parole) / Canceled (erreur → CancellationDetails)
- recognize_once = UNE phrase (s'arrête au 1er silence) → long audio / réunion = start_continuous_recognition()
  + événements recognizing / recognized
- vs module 3 : transcriptions.create = fichier entier ; Speech SDK = fichier OU micro en direct + statut détaillé

## Unité 4 — Text to speech
- Miroir de la reconnaissance : SpeechConfig + AudioOutputConfig → SpeechSynthesizer → speak_text_async(texte).get()
- AudioOutputConfig : use_default_speaker=True (défaut) / filename="x.wav" / None (→ result.audio_data en mémoire)
- Résultat : reason, audio_data, result_id, properties
- reason : SynthesizingAudioCompleted (OK) / Canceled → cancellation_details.reason + .error_details
- VM sans haut-parleur → filename= ou None
- SSML : speak_ssml_async(ssml) (unité 6) ; voix off ContosoPay = même chose en HTTP direct

## Unité 5 — Audio format and voices
- Réglés sur SpeechConfig, AVANT de créer le SpeechSynthesizer
- Format : speech_config.set_speech_synthesis_output_format(SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm)
  → type de fichier (Riff=WAV, MP3, Ogg…) + fréquence (8/16/24/48 kHz) + bits + mono
  → centre d'appels 8 kHz ; web/mobile MP3/Opus ; vidéo/podcast WAV 24-48 kHz
  → REST : en-tête X-Microsoft-OutputFormat (voix off ContosoPay : riff-48khz-16bit-mono-pcm)
- Voix : speech_config.speech_synthesis_voice_name = "en-US-Brian:DragonHDLatestNeural"
  → <langue-PAYS>-<Nom><Type> : Neural (standard), Multilingual (mots d'autres langues), DragonHD (plus expressive)

## Unité 6 — SSML
- XML qui décrit COMMENT dire le texte ; envoi : speak_ssml_async(ssml) (au lieu de speak_text_async)
- <mstts:express-as style="cheerful"> = style (voix neuronales)
- <break strength="weak"/> ou time="500ms" = pause
- <phoneme alphabet="sapi" ph="..."> = prononciation exacte ; <sub alias="..."> = prononciation par substitution (plus simple)
- <prosody rate pitch volume> = débit, hauteur, volume
- <say-as interpret-as="date|time|telephone..."> = interpréter une chaîne
- <audio src="..."> = insérer un son enregistré
- Plusieurs <voice> dans un même SSML = dialogue entre voix
- Déjà utilisé : voix off ContosoPay (speak, voice, prosody, sub)

## Lab — voice-mail (TTS + STT, Entra ID)
- .env : FOUNDRY_ENDPOINT=https://ai103-samir-resource.cognitiveservices.azure.com/ (domaine cognitiveservices pour le SDK Speech)
- SpeechConfig(token_credential=DefaultAzureCredential(...), endpoint=...) → pas de clé
- TTS : AudioOutputConfig(filename="greeting.wav") + SpeechSynthesizer + speak_text_async → SynthesizingAudioCompleted
- STT : AudioConfig(filename=wav) + SpeechRecognizer + recognize_once_async → RecognizedSpeech, result.text
- Erreur → ResultReason.Canceled + result.cancellation_details (reason, error_details)
- Voix HD : en-US-Serena:DragonHDLatestNeural
- Observation : chiffres mal transcrits ("ON555123456") → phrase list / Custom Speech pour améliorer
- VM sans audio : fichiers WAV en entrée/sortie, playsound dans un try, écoute via scp
