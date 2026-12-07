from dotenv import load_dotenv
import os
from playsound3 import playsound

# Import namespaces
from azure.identity import DefaultAzureCredential
import azure.cognitiveservices.speech as speech_sdk


def main():
    try:
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        foundry_endpoint = os.getenv('FOUNDRY_ENDPOINT')

        # Create speech_config using Entra ID authentication
        credential = DefaultAzureCredential(exclude_managed_identity_credential=True)
        speech_config = speech_sdk.SpeechConfig(
            token_credential=credential,
            endpoint=foundry_endpoint)

        # Loop until user quits
        inputText = ""
        while inputText.lower() != "3":
            inputText = input("Choose an option:\n1: Record a greeting\n2: Transcribe messages\n3: Exit\n")
            if inputText == "1":
                record_greeting(speech_config)
            elif inputText == "2":
                transcribe_messages(speech_config)
            elif inputText != "3":
                print("Invalid option, please try again.")

    except Exception as ex:
        print(ex)


def show_cancel(result):
    if result.reason == speech_sdk.ResultReason.Canceled:
        d = result.cancellation_details
        print(f"  Canceled: {d.reason} | {d.error_details}")


# record_greeting function  (TEXT -> SPEECH)
def record_greeting(speech_config):
    print("Recording greeting...")
    greeting_message = input("Enter your greeting message: ")

    # Synthesize the greeting message to an audio file
    output_file = "greeting.wav"
    audio_config = speech_sdk.audio.AudioOutputConfig(filename=output_file)
    speech_config.speech_synthesis_voice_name = "en-US-Serena:DragonHDLatestNeural"
    speech_synthesizer = speech_sdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config)

    result = speech_synthesizer.speak_text_async(greeting_message).get()
    if result.reason == speech_sdk.ResultReason.SynthesizingAudioCompleted:
        print(f"Greeting recorded and saved to {output_file}")
        speech_synthesizer = None  # release the file
    else:
        print("Error recording greeting: {}".format(result.reason))
        show_cancel(result)


# transcribe_messages function  (SPEECH -> TEXT)
def transcribe_messages(speech_config):
    print("Transcribing messages...")
    messages_folder = 'messages'
    for file_name in sorted(os.listdir(messages_folder)):
        if file_name.endswith('.wav'):
            print(f"\nTranscribing {file_name}...")
            file_path = os.path.join(messages_folder, file_name)
            try:
                playsound(file_path)
            except Exception:
                pass  # no speaker on the VM

            # Transcribe the audio file
            audio_config = speech_sdk.audio.AudioConfig(filename=file_path)
            speech_recognizer = speech_sdk.SpeechRecognizer(
                speech_config=speech_config,
                audio_config=audio_config)
            result = speech_recognizer.recognize_once_async().get()
            if result.reason == speech_sdk.ResultReason.RecognizedSpeech:
                print(f"Transcription: {result.text}")
            else:
                print("Error transcribing message: {}".format(result.reason))
                show_cancel(result)


if __name__ == "__main__":
    main()
