import os
from pathlib import Path
from dotenv import load_dotenv

# Import namespaces
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider


def play(path):
    """La VM n'a pas de haut-parleur : on tente la lecture, sinon on continue sans bloquer."""
    try:
        from playsound3 import playsound
        playsound(path)
    except Exception:
        print(f"(Lecture audio impossible sur la VM — fichier transcrit : {path})")


def main():
    try:
        # Clear the console
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        endpoint = os.getenv("MODEL_ENDPOINT")
        model_deployment = os.getenv("MODEL_NAME")
        file_path = Path(__file__).parent / "speech.wav"

        # Play the speech file
        play(file_path)

        # Create the Azure OpenAI client
        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(exclude_managed_identity_credential=True), "https://ai.azure.com/.default"
        )
        client = AzureOpenAI(
            azure_endpoint=endpoint,
            azure_ad_token_provider=token_provider,
            api_version="2025-03-01-preview",
        )

        # Call model to transcribe audio file
        with open(file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=model_deployment,
                file=audio_file,
                response_format="text",
            )

        print(transcription)

    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()
