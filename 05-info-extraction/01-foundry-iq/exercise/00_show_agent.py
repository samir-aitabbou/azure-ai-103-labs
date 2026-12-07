"""Affiche la définition (outils) de la dernière version de l'agent — lecture seule."""
import os, json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()
with (
    DefaultAzureCredential(exclude_managed_identity_credential=True) as cred,
    AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred) as project,
):
    agent = project.agents.get(agent_name=os.environ["AGENT_NAME"])
    latest = agent.versions["latest"] if hasattr(agent, "versions") else agent
    d = latest.as_dict() if hasattr(latest, "as_dict") else dict(latest)
    tools = d.get("definition", {}).get("tools", d)
    print(json.dumps(tools, indent=2, ensure_ascii=False))
