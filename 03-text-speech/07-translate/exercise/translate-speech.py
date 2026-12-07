import os
import sys
from dotenv import load_dotenv

# Import namespaces
from azure.identity import DefaultAzureCredential
import azure.cognitiveservices.speech as speech_sdk

# VM without microphone: English WAV from the module 4 lab (or pass another file as argument)
DEFAULT_WAV = os.path.expanduser(
    "~/azureAi/03-text-speech/04-azure-speech/exercise/messages/message_2.wav")


def main():
    try:
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        foundry_endpoint = os.getenv('FOUNDRY_ENDPOINT')
        input_wav = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WAV

        # Configure translation
        credential = DefaultAzureCredential(exclude_managed_identity_credential=True)
        translation_cfg = speech_sdk.translation.SpeechTranslationConfig(
            token_credential=credential,
            endpoint=foundry_endpoint
        )
        translation_cfg.speech_recognition_language = 'en-US'
        translation_cfg.add_target_language('fr')
        translation_cfg.add_target_language('es')
        translation_cfg.add_target_language('hi')
        audio_in_cfg = speech_sdk.AudioConfig(filename=input_wav)          # lab: use_default_microphone=True
        translator = speech_sdk.translation.TranslationRecognizer(
            translation_config=translation_cfg,
            audio_config=audio_in_cfg
        )
        print('Ready to translate from', translation_cfg.speech_recognition_language)

        # Configure speech for synthesis of translations
        speech_cfg = speech_sdk.SpeechConfig(token_credential=credential, endpoint=foundry_endpoint)
        voices = {
            "fr": "fr-FR-HenriNeural",
            "es": "es-ES-ElviraNeural",
            "hi": "hi-IN-MadhurNeural"
        }
        print('Ready to use speech service.')

        # Translate user speech
        print(f"Translating audio file {os.path.basename(input_wav)}...")
        translation_results = translator.recognize_once_async().get()
        if translation_results.reason != speech_sdk.ResultReason.TranslatedSpeech:
            print("Translation failed:", translation_results.reason)
            if translation_results.reason == speech_sdk.ResultReason.Canceled:
                print(translation_results.cancellation_details.error_details)
            return
        print(f"Translating '{translation_results.text}'")

        # Print and speak the translation results (manual synthesis: one synthesizer per language)
        translations = translation_results.translations
        for translation_language in translations:
            print(f"{translation_language}: '{translations[translation_language]}'")

            speech_cfg.speech_synthesis_voice_name = voices.get(translation_language)
            out_file = f"translation_{translation_language}.wav"
            audio_out_cfg = speech_sdk.audio.AudioOutputConfig(filename=out_file)   # lab: use_default_speaker=True
            speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_cfg, audio_out_cfg)
            speak = speech_synthesizer.speak_text_async(translations[translation_language]).get()
            speech_synthesizer = None  # release the file

            if speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted:
                print(speak.reason)
            else:
                print(f"   → {out_file}")

    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()
