"""Connexion commune pour tous les scripts de ce dossier."""
import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

load_dotenv(find_dotenv())

MODEL = os.environ["MODEL_DEPLOYMENT"]

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)

client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=token_provider,
)
