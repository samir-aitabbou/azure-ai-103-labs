"""Appelle le workflow ContosoPay depuis le code (un workflow s'appelle comme un agent)."""
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()
endpoint = os.environ["PROJECT_ENDPOINT"]
workflow_name = os.environ["WORKFLOW_NAME"]

with (
    DefaultAzureCredential(exclude_managed_identity_credential=True) as credential,
    AIProjectClient(endpoint=endpoint, credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    conversation = openai_client.conversations.create()
    print(f"Created conversation (id: {conversation.id})")

    # Exécuter le workflow en streaming
    stream = openai_client.responses.create(
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": workflow_name, "type": "agent_reference"}},
        input="Start",
        stream=True,
    )

    for event in stream:
        # Progression : une action (nœud) du workflow vient de se terminer
        if event.type == "response.output_item.done":
            item = event.item
            if getattr(item, "type", "") == "workflow_action":
                print(f"  [action] {getattr(item, 'action_id', '?')} → {getattr(item, 'status', '?')}")
        # Fin du workflow
        if event.type == "response.completed":
            print("\n===== Workflow completed =====")
            response = openai_client.responses.retrieve(event.response.id)
            print(response.output_text)

    openai_client.conversations.delete(conversation_id=conversation.id)
    print("\nConversation deleted")
