"""Appeler un agent (nouveau Foundry) créé dans le portail, depuis Python."""
import os
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv(find_dotenv())
AGENT_NAME = "travel-agent"

# Client OpenAI v1 pointé sur le PROJECT endpoint (là où vivent agents et conversations)
token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{os.environ['PROJECT_ENDPOINT']}/openai/v1/", api_key=token_provider)

conversation = client.conversations.create()          # état géré par le service
print("Conversation :", conversation.id)

for question in ["Je veux partir en Islande en mars, c'est une bonne idée ?",
                 "Et pour les aurores boréales ?",
                 "Quel restaurant me conseilles-tu à Reykjavik ?"]:
    response = client.responses.create(
        conversation=conversation.id,
        input=question,
        extra_body={"agent_reference": {"name": AGENT_NAME, "type": "agent_reference"}},
    )
    print(f"\nToi   : {question}\nAgent : {response.output_text}")
