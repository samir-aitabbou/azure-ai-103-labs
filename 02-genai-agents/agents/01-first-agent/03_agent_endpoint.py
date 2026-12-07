"""Appeler l'endpoint STABLE de l'agent (protocole Responses), sans SDK OpenAI."""
import os, requests
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential

load_dotenv(find_dotenv())
URL = (f"{os.environ['PROJECT_ENDPOINT']}/agents/travel-agent/endpoint/protocols/openai/responses"
       "?api-version=2025-11-15-preview")
token = DefaultAzureCredential().get_token("https://ai.azure.com/.default").token   # Entra ID, pas de clé

def ask(text):
    r = requests.post(URL, headers={"Authorization": f"Bearer {token}"}, json={"input": text}, timeout=120)
    if r.status_code != 200:
        return f"HTTP {r.status_code} : {r.text[:300]}"
    d = r.json()
    return " ".join(c["text"] for o in d.get("output", []) for c in (o.get("content") or [])
                    if c.get("type") == "output_text")

print("URL :", URL.split("?")[0])
print("\n1) Je veux partir en Islande en mars, c'est une bonne idée ?\n→", ask("Je veux partir en Islande en mars, c'est une bonne idée ?")[:300])
print("\n2) Et pour les aurores boréales ?   (2e appel, SANS historique)\n→", ask("Et pour les aurores boréales ?")[:300])
