from dotenv import load_dotenv
import os

# Import namespaces
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient


def main():
    try:
        # Clear the console
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        foundry_endpoint = os.getenv('FOUNDRY_ENDPOINT')
        agent_name = os.getenv('AGENT_NAME')

        # Get project client
        # (VM hors Azure : on exclut l'identité managée, sinon la sonde IMDS bloque)
        project_client = AIProjectClient(
            endpoint=foundry_endpoint,
            credential=DefaultAzureCredential(exclude_managed_identity_credential=True),
        )

        # Get an OpenAI client
        openai_client = project_client.get_openai_client()

        # Use the agent to get a response
        prompt = input("User prompt: ")
        response = openai_client.responses.create(
            input=[{"role": "user", "content": prompt}],
            extra_body={"agent_reference": {"name": agent_name, "type": "agent_reference"}},
        )

        print(f"{agent_name}: {response.output_text}")

        # Outils réellement appelés par l'agent (résumé lisible)
        print("\nTool calls:")
        for item in response.output:
            if item.type == "mcp_call":
                print(f"  - {item.server_label} / {item.name}")
            elif item.type == "mcp_list_tools":
                print(f"  (catalogue découvert : {', '.join(t.name for t in item.tools)})")

        # Détail complet demandé par le lab (désactivé par défaut : très long)
        if os.getenv("SHOW_DETAILS") == "1":
            print(f"\nResponse Details: {response.model_dump_json(indent=2)}")

    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()
