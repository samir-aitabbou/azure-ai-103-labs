# Module 6 — Voice Live agent
- Conversation vocale TEMPS RÉEL (≠ fichiers des modules 4/5)
- WebSocket bidirectionnel ; STT → LLM/agent → TTS dans un seul service, faible latence
- Extras : VAD (détection fin de parole), barge-in (interruption), suppression bruit/écho, avatar
- 3 approches : API (événements JSON sur WebSocket) | SDK Python azure-ai-voicelive | intégration agent Foundry
- Lab : nécessite micro + haut-parleur → pas sur la VM (navigateur ou Windows)

## Unité 1 — Intro
- Voice Live = speech-to-speech faible latence, sans orchestrer soi-même STT + LLM + TTS
- Objectifs : WebSocket bidirectionnel | configurer la session | event handlers | Voice Live + agent Foundry

## Unité 2 — Voice Live API
- WebSocket wss:// + événements JSON ; client events (→ serveur) / server events (→ client)
- Audio PCM16, G.711 ; voix OpenAI (alloy) ou Azure (custom) ; avatar WebRTC ; bruit + écho intégrés
- Auth Entra : rôle Cognitive Services User, scope https://ai.azure.com/.default (ou cognitiveservices.azure.com/.default), Authorization: Bearer
- Auth clé : header api-key (PAS dans un navigateur) OU query ?api-key= (chiffré en wss)
- Endpoint PROJET (agent) : wss://<res>.services.ai.azure.com/voice-live/realtime?api-version=2025-10-01 + agent_id/project_id
- Endpoint MODÈLE : wss://<res>.cognitiveservices.azure.com/voice-live/realtime?api-version=2025-10-01 + model=
- Client : session.update (souvent 1er), input_audio_buffer.append/commit/clear, response.create, session.avatar.connect (SDP)
- Serveur : session.updated, conversation.item.created, response.done
- session.update : modalities, voice, instructions, input/output_audio_format, turn_detection (azure_semantic_vad), temperature, max_response_output_tokens
- input_audio_noise_reduction = azure_deep_noise_suppression ; input_audio_echo_cancellation = server_echo_cancellation

## Unité 3 — SDK Python azure-ai-voicelive
- ASYNC ONLY depuis 1.0.0 (sync déprécié) : asyncio.run, async with connect(...), async for evt in conn
- Auth : AzureKeyCredential (azure.core.credentials) | DefaultAzureCredential de azure.identity.AIO (prod)
- connect(endpoint, credential, model="gpt-4o")
- await conn.session.update(session=RequestSession(modalities=[Modality.TEXT, Modality.AUDIO], instructions, input/output_audio_format=PCM16, turn_detection=ServerVad(threshold, prefix_padding_ms, silence_duration_ms)))
- Events : SESSION_UPDATED → démarrer micro | INPUT_AUDIO_BUFFER_SPEECH_STARTED → COUPER la lecture + annuler réponse (barge-in, sinon l'agent parle par-dessus) | RESPONSE_AUDIO_DELTA → jouer event.delta | RESPONSE_DONE | ERROR → event.error.message

## Unité 4 — Voice Live agent
- Agent > modèle direct : instructions/config DANS l'agent, client inchangé si l'agent évolue, connexion par nom, séparation logique/voix
- Portail : playground → voice mode → Language, VAD, audio enhancement, Voice (ton/débit), Interim response, Avatar
- Code : create_version(..., metadata=...) ; clé "microsoft.voice-live.configuration" ; LIMITE 512 car./valeur → chunk_config (.1, .2…)
  voice en-US-Ava:DragonHDLatestNeural (azure-standard) ; input_audio_transcription model=azure-speech ;
  azure_semantic_vad + semantic_detection_v1_multilingual ; azure_deep_noise_suppression ; server_echo_cancellation
- Client : connect(endpoint, credential=AzureCliCredential (aio), api_version="2026-01-01-preview", agent_config={agent_name, project_name})
- Pattern : VoiceAssistant (session + events) + AudioProcessor (PyAudio, 24 kHz PCM16 mono, chunks 50 ms)
- Micro → base64 → input_audio_buffer.append ; callback thread → asyncio.run_coroutine_threadsafe
- Events : SESSION_UPDATED (start mic) | SPEECH_STARTED (clear_playback_queue = barge-in) | SPEECH_STOPPED |
  CONVERSATION_ITEM_INPUT_AUDIO_TRANSCRIPTION_COMPLETED (You:) | RESPONSE_AUDIO_DELTA (queue) | RESPONSE_AUDIO_TRANSCRIPT_DONE (Agent:) | RESPONSE_AUDIO_DONE | ERROR
- Lab : PyAudio + micro → sur Windows, pas la VM

## Lab — Voice Live agent
- Portail : agent chat-agent + Voice mode (Listening → Processing → Speaking, cc = texte, interruption possible)
- Client sur WINDOWS (micro) : Python 3.12 OK, Azure CLI via winget --source winget, az login --use-device-code
- .env : AZURE_VOICELIVE_ENDPOINT=https://ai103-samir-resource.services.ai.azure.com/ (base, SANS /api/projects)
         AZURE_VOICELIVE_PROJECT_NAME=ai103-chat-app ; AZURE_VOICELIVE_AGENT_ID=chat-agent (sensible à la casse)
- connect(endpoint, credential=AzureCliCredential, api_version="2026-01-01-preview", agent_config=AgentConfig({...}))
- Résultat : réponse vocale en français sans config (VAD/transcription multilingue)
