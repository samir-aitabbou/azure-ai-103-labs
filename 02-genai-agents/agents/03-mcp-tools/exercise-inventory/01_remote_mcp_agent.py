import os
from dotenv import load_dotenv

# Add references
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, MCPTool
from openai.types.responses.response_input_param import McpApprovalResponse, ResponseInputParam

load_dotenv()
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")

QUESTION = "Give me the Azure CLI commands to create an Azure Container App with a managed identity."

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    # Initialize agent MCP tool (serveur MCP DISTANT : c'est Foundry qui l'appelle)
    mcp_tool = MCPTool(
        server_label="api-specs",
        server_url="https://learn.microsoft.com/api/mcp",
        require_approval="always",
    )

    # Create a new agent with the MCP tool
    agent = project_client.agents.create_version(
        agent_name="MyAgent",
        definition=PromptAgentDefinition(
            model=model_deployment,
            instructions="You are a helpful agent that can use MCP tools to assist users. Use the available MCP tools to answer questions and perform tasks.",
            tools=[mcp_tool],
        ),
    )
    print(f"Agent created (id: {agent.id}, name: {agent.name}, version: {agent.version})")

    try:
        conversation = openai_client.conversations.create()
        print(f"Created conversation (id: {conversation.id})")

        # Send initial request that will trigger the MCP tool
        response = openai_client.responses.create(
            conversation=conversation.id,
            input=QUESTION,
            extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
        )

        # Process MCP approval requests (boucle : il peut y en avoir plusieurs)
        while True:
            print("  Items :", [i.type for i in response.output])
            input_list: ResponseInputParam = []
            for item in response.output:
                if item.type == "mcp_approval_request":
                    print(f"  [approbation] {item.server_label}.{item.name}  args={item.arguments}")
                    if item.server_label == "api-specs" and item.id:
                        input_list.append(
                            McpApprovalResponse(
                                type="mcp_approval_response",
                                approve=True,
                                approval_request_id=item.id,
                            )
                        )
            if not input_list:
                break
            response = openai_client.responses.create(
                input=input_list,
                previous_response_id=response.id,
                extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
            )

        print(f"\nAgent response: {response.output_text}")

    finally:
        project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
        print("Agent deleted")
