import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# 0. Charger les variables du fichier .env
load_dotenv()

project_endpoint = os.environ["PROJECT_ENDPOINT"]
model_deployment = os.environ["MODEL_DEPLOYMENT"]
api_version = os.environ["OPENAI_API_VERSION"]

# 1. Connexion au projet avec Entra ID (pas de clé)
project_client = AIProjectClient(
    credential=DefaultAzureCredential(),
    endpoint=project_endpoint,
)

# 2. Récupérer un client OpenAI à partir du projet
openai_client = project_client.get_openai_client(api_version=api_version)

# 3. Envoyer un prompt avec l'API Responses
response = openai_client.responses.create(
    model=model_deployment,
    input="Explique en 2 phrases ce qu'est un RAG.",
)

print(response.output_text)