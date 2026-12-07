import os
import sys
import base64
from pathlib import Path
from dotenv import load_dotenv

# Add references
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

ORANGE_URL = "https://microsoftlearning.github.io/mslearn-ai-vision/Labfiles/gen-ai-vision/orange.jpeg"


def image_reference():
    """Step 1 of the lab: web URL. Step 2: local file passed as argument → Base64 data URL."""
    if len(sys.argv) < 2:
        return ORANGE_URL, "web URL (orange.jpeg)"
    image_path = Path(sys.argv[1])
    image_format = image_path.suffix.lstrip(".").lower().replace("jpg", "jpeg")
    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode("utf-8")
    return f"data:image/{image_format};base64,{image_data}", f"local file {image_path.name} (Base64 data URL)"


def main():

    # Clear the console
    os.system('cls' if os.name == 'nt' else 'clear')

    try:

        # Get configuration settings
        load_dotenv()
        openai_endpoint = os.getenv("ENDPOINT")
        model_deployment = os.getenv("MODEL_DEPLOYMENT")

        # Create an OpenAI client
        credential = DefaultAzureCredential(exclude_managed_identity_credential=True)
        token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
        client = OpenAI(
            base_url=openai_endpoint,
            api_key=token_provider()
        )

        image_url, source = image_reference()
        print(f"Model: {model_deployment} | image: {source}")

        # Initialize prompts
        system_message = "You are an AI assistant in a grocery store that sells fruit. You provide detailed answers to questions about produce."
        prompt = ""

        # Loop until the user types 'quit'
        while True:
            prompt = input("\nAsk a question about the image\n(or type 'quit' to exit)\n")
            if prompt.lower() == "quit":
                break
            elif len(prompt) == 0:
                print("Please enter a question.\n")
            else:
                print("Getting a response ...\n")

                # Get a response to image input
                response = client.responses.create(
                    model=model_deployment,
                    input=[
                        {"role": "developer", "content": system_message},
                        {"role": "user", "content": [
                            {"type": "input_text", "text": prompt},
                            {"type": "input_image", "image_url": image_url}
                        ]}
                    ]
                )
                print(response.output_text)

    except Exception as ex:
        print(ex)


if __name__ == '__main__':
    main()
