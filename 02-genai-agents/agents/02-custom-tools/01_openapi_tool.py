"""Outil OpenAPI : l'agent appelle l'API externe LUI-MÊME (aucune boucle côté client)."""
import os
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv(find_dotenv())
tp = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{os.environ['PROJECT_ENDPOINT']}/openai/v1/", api_key=tp)

r = client.responses.create(input="Quel temps fait-il en ce moment à Chamonix ?",
                            extra_body={"agent_reference": {"name": "weather-agent", "type": "agent_reference"}})
print("Items :", [i.type for i in r.output])
print("Agent :", r.output_text)
