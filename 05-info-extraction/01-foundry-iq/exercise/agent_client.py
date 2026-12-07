"""Client de product-expert-agent (Foundry IQ) avec approbation manuelle des recherches MCP."""
import os
import json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()
project_endpoint = os.environ["PROJECT_ENDPOINT"]
agent_name = os.environ["AGENT_NAME"]

# Connect to the project and agent
credential = DefaultAzureCredential(
    exclude_environment_credential=True,
    exclude_managed_identity_credential=True,
)
project_client = AIProjectClient(credential=credential, endpoint=project_endpoint)
openai_client = project_client.get_openai_client()

agent = project_client.agents.get(agent_name=agent_name)
print(f"Connected to agent: {agent.name} (id: {agent.id})\n")

conversation = openai_client.conversations.create(items=[])
print(f"Created conversation (id: {conversation.id})\n")

conversation_history = []   # historique côté client (pour la commande 'history')


def send_message_to_agent(user_message: str) -> str:
    # Add user message to the conversation
    openai_client.conversations.items.create(
        conversation_id=conversation.id,
        items=[{"type": "message", "role": "user", "content": user_message}],
    )
    conversation_history.append({"role": "user", "content": user_message})

    # Create a response using the agent
    response = openai_client.responses.create(
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
        input="",
    )

    # Loop until a response has no pending approval requests (zero, one, or many)
    while True:
        approval_requests = [
            item for item in (getattr(response, "output", None) or [])
            if getattr(item, "type", None) == "mcp_approval_request"
        ]
        if not approval_requests:
            break

        approval_items = []
        for req in approval_requests:
            print(f"[Approval required for: {req.name}]")
            print(f"Server: {req.server_label}")
            try:
                print(f"Arguments: {json.dumps(json.loads(req.arguments), indent=2)}\n")
            except Exception:
                print(f"Arguments: {req.arguments}\n")

            approved = input("Approve this action? (yes/no): ").strip().lower() in ("yes", "y")
            print("Approving action...\n" if approved else "Action denied.\n")
            approval_items.append({
                "type": "mcp_approval_response",
                "approval_request_id": req.id,
                "approve": approved,
            })

        # Send the approval decisions (dans la conversation) and fetch the next response
        openai_client.conversations.items.create(conversation_id=conversation.id, items=approval_items)
        response = openai_client.responses.create(
            conversation=conversation.id,
            extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
            input="",
        )

    print("  Items :", [i.type for i in response.output])   # ajout : voir le flux
    answer = response.output_text
    conversation_history.append({"role": "assistant", "content": answer})
    return answer


def display_conversation_history():
    print("\n===== Conversation history =====")
    for msg in conversation_history:
        print(f"\n{msg['role'].upper()}: {msg['content']}")
    print("================================\n")


if __name__ == "__main__":
    print("Commands: 'history' to show the conversation, 'quit' to exit.\n")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "history":
            display_conversation_history()
            continue
        try:
            print(f"\nAgent: {send_message_to_agent(user_input)}\n")
        except Exception as e:
            print(f"\n[Error] {e}\n")
