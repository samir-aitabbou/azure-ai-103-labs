"""L'agent choisit et appelle ses outils tout seul (pas de boucle côté client)."""
import os
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv(find_dotenv())
tp = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{os.environ['PROJECT_ENDPOINT']}/openai/v1/", api_key=tp)
AGENT = {"agent_reference": {"name": "travel-agent", "type": "agent_reference"}}

QUESTIONS = [
    "Quels hôtels Margie's Travel propose-t-il à Londres ?",                       # file_search
    "Quel temps fait-il en ce moment à Dubaï ?",                                     # web_search
    "J'ai 2400 € pour 6 nuits : combien par nuit, et que reste-t-il si l'hôtel coûte 310 € la nuit ?",  # code
]

conv = client.conversations.create()
for q in QUESTIONS:
    r = client.responses.create(conversation=conv.id, input=q, extra_body=AGENT)
    outils = [f"{i.type}:{getattr(i, 'name', '')}" for i in r.output if i.type.endswith("_call")]
    print(f"\nToi    : {q}\nOutils : {outils or 'aucun'}  |  tokens in : {r.usage.input_tokens}")
    print(f"Agent  : {r.output_text[:500]}")
