"""Plan B : code interpreter + fichier CSV + récupération du graphique généré."""
import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv(find_dotenv())
tp = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=tp)

f = client.files.create(file=open("data/system_performance.csv", "rb"), purpose="assistants")
r = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="Use the python tool for all data analysis. Save charts as PNG files.",
    input="Analyze system_performance.csv: list periods where CPU usage exceeded 80%, "
          "then create a line chart of CPU usage over time.",
    tools=[{"type": "code_interpreter", "container": {"type": "auto", "file_ids": [f.id]}}],
)
print(r.output_text)
Path("agent_outputs").mkdir(exist_ok=True)
for item in r.output:
    if item.type == "message":
        for c in item.content:
            for ann in getattr(c, "annotations", None) or []:
                if getattr(ann, "type", "") == "container_file_citation":
                    data = client.containers.files.content.retrieve(file_id=ann.file_id, container_id=ann.container_id)
                    p = Path("agent_outputs") / ann.filename
                    p.write_bytes(data.read())
                    print("Graphique enregistré :", p)
client.files.delete(f.id)
