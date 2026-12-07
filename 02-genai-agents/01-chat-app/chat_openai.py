import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

load_dotenv(find_dotenv())

# 1. Fournisseur de jetons Entra ID (remplace la clé API)
token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)

# 2. Client OpenAI standard pointé sur l'endpoint Azure OpenAI v1
openai_client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=token_provider,
)

# 3. Même prompt, même API Responses
response = openai_client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    input="Explique en 2 phrases ce qu'est un RAG.",
)

print(response.output_text)
