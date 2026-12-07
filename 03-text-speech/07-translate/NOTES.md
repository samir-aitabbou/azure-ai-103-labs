# Module 7 — Translate text and speech (Foundry Tools)
- Texte → Azure Translator (texte → texte, plusieurs langues cibles possibles)
- Parole → Azure Speech, speech translation (audio → texte traduit, + audio traduit via TTS)
- STT (module 4) = même langue ; speech translation = autre(s) langue(s)
- Même ressource Foundry (ai103-samir-resource) ; VM sans micro → fichiers audio

## Unité 1 — Intro
- Traduction humaine = lente et coûteuse → machine translation (modèles IA)
- Difficulté : règles linguistiques + expressions idiomatiques des 2 langues
- Deux cas : documents texte / langage parlé

## Unité 3 — Translate text (Azure Translator)
- 90+ langues (137 au code) ; texte (modèle par défaut OU LLM) ; documents sync/async en gardant la structure ; modèles custom
- Portail Foundry : playgrounds texte + document (comparer défaut vs LLM, code d'exemple)
- Endpoints : global api.cognitive.microsofttranslator.com | régionaux api-nam / api-apc / api-eur | Foundry {res}.cognitiveservices.azure.com/
- SDK : azure.ai.translation.text → TextTranslationClient(credential=AzureKeyCredential, endpoint=… OU region=…)
- get_supported_languages(scope="translation") → nom + code ISO
- translate(body=[InputTextItem(text=…)], to_language=["fr","en"], from_language optionnel → détection auto)
  résultat : translation.detected_language ; translation.translations[i].to / .text
- transliterate(body=…, language="ja", from_script="Jpan", to_script="Latn") → change l'ÉCRITURE, pas la langue (こんにちは → Kon'nichiwa)

## Unité 4 — Translate speech (Azure Speech)
- speech_sdk.translation.SpeechTranslationConfig(subscription, endpoint|region) + TranslationRecognizer(translation_config, audio_config)
- Source : speech_recognition_language = "en-US" (code complet) ; cibles : add_target_language("fr"), ("ja") (codes courts)
- recognize_once_async().get() → result.text (reconnu) + result.translations (dict {lang: texte})
- Speech-to-speech :
  * MANUELLE : SpeechConfig + AudioOutputConfig séparés, SpeechSynthesizer par langue, speech_synthesis_voice_name (fr-FR-HenriNeural, ja-JP-NanamiNeural) → MULTI-langues OK
  * ÉVÉNEMENTIELLE : translation_cfg.voice_name + translator.synthesizing.connect(cb) → evt.result.audio (bytes, 0 = fin) → 1:1 SEULEMENT
- VM sans micro : AudioConfig(filename=...) / AudioOutputConfig(filename=...)

## Lab — translators
- .env : FOUNDRY_ENDPOINT=https://ai103-samir-resource.cognitiveservices.azure.com/ (même endpoint pour Translator ET Speech), auth Entra
- Texte : TextTranslationClient → get_supported_languages = 156 langues ; translate(to_language=[code]) avec détection auto de la source
- Parole : WAV en-US "Are you still on for coffee…" → fr / es / hi en UN appel (result.translations)
  synthèse MANUELLE (3 langues) : SpeechSynthesizer par langue → translation_fr/es/hi.wav (Henri, Elvira, Madhur)
- Succès traduction = ResultReason.TranslatedSpeech (≠ RecognizedSpeech du STT)
