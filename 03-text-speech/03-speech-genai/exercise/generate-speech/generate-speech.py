import os
from pathlib import Path
from dotenv import load_dotenv

# Import namespaces
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider


def play(path):
    """La VM n'a pas de haut-parleur : on tente la lecture, sinon on indique le fichier à écouter."""
    try:
        from playsound3 import playsound
        playsound(path)
    except Exception:
        print(f"(Lecture audio impossible sur la VM — fichier à écouter : {path})")


def main():
    try:
        # Clear the console
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        endpoint = os.getenv("MODEL_ENDPOINT")
        model_deployment = os.getenv("MODEL_NAME")
        speech_file_path = Path(__file__).parent / "speech.mp3"

        # Create the Azure OpenAI client
        # (VM hors Azure : on exclut l'identité managée, sinon la sonde IMDS bloque)
        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(exclude_managed_identity_credential=True), "https://ai.azure.com/.default"
        )
        client = AzureOpenAI(
            azure_endpoint=endpoint,
            azure_ad_token_provider=token_provider,
            api_version="2025-03-01-preview",
        )

        # Generate speech and save to file
        with client.audio.speech.with_streaming_response.create(
            model=model_deployment,
            voice="alloy",
            input="My voice is my passport!",
            instructions="Speak in a serious tone.",
        ) as response:
            response.stream_to_file(speech_file_path)
        print(f"Speech saved to {speech_file_path} ({speech_file_path.stat().st_size} bytes)")

        # Play the generated speech file
        play(speech_file_path)

    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()
