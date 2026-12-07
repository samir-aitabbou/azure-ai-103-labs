"""Crée une nouvelle version de l'agent avec approbation obligatoire sur l'outil Foundry IQ (kb-...)."""
import os, json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

load_dotenv()
AGENT = os.environ["AGENT_NAME"]

with (
    DefaultAzureCredential(exclude_managed_identity_credential=True) as cred,
    AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred) as project,
):
    latest = project.agents.get(agent_name=AGENT).versions["latest"]
    definition = latest.as_dict()["definition"]          # modèle + instructions + outils actuels
    print("Version actuelle :", latest.as_dict().get("version"))

    for tool in definition["tools"]:
        if tool.get("type") == "mcp" and tool.get("server_label", "").startswith("kb-"):
            tool["require_approval"] = "always"           # seul l'outil Foundry IQ change
            print("Approbation activée sur :", tool["server_label"])

    new = project.agents.create_version(agent_name=AGENT, definition=PromptAgentDefinition(definition))
    print("Nouvelle version :", new.version)
    print(json.dumps([{k: t.get(k) for k in ("server_label", "require_approval")}
                      for t in new.as_dict()["definition"]["tools"]], indent=2))
