"""Diagnostic : quelles adresses et méthodes utilise le SDK ?"""
import os, inspect
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from azure.ai.projects import AIProjectClient
from openai import OpenAI

load_dotenv(find_dotenv())
ep = os.environ["PROJECT_ENDPOINT"]
project = AIProjectClient(credential=DefaultAzureCredential(), endpoint=ep)

print("1. Signature get_openai_client :", inspect.signature(project.get_openai_client))
c = project.get_openai_client(api_version=os.environ["OPENAI_API_VERSION"])
print("2. base_url du client renvoyé :", c.base_url)
print("3. Méthodes de project.agents :", [m for m in dir(project.agents) if not m.startswith("_")])

print("\n4. Test : client OpenAI v1 sur le project endpoint")
tp = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
v1 = OpenAI(base_url=f"{ep}/openai/v1/", api_key=tp)
try:
    conv = v1.conversations.create()
    print("   ✅ conversation créée :", conv.id)
    r = v1.responses.create(conversation=conv.id, input="Bonjour, qui es-tu ?",
                            extra_body={"agent": {"name": "travel-agent", "type": "agent_reference"}})
    print("   ✅ réponse de l'agent :", r.output_text[:200])
except Exception as e:
    print("   ❌", type(e).__name__, str(e)[:300])
