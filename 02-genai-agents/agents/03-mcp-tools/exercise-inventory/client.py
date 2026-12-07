import os
import sys
import asyncio
import json
from dotenv import load_dotenv
from contextlib import AsyncExitStack
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.projects.models import PromptAgentDefinition, FunctionTool
from openai.types.responses.response_input_param import FunctionCallOutput, ResponseInputParam

# Add references
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
project_endpoint = os.getenv("PROJECT_ENDPOINT")
model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")


async def connect_to_server(exit_stack: AsyncExitStack):
    server_params = StdioServerParameters(
        command=sys.executable,   # même python que le venv actif
        args=["server.py"],
        env=None
    )

    # Start the MCP server (le client lance le serveur en sous-processus, transport stdio)
    stdio_transport = await exit_stack.enter_async_context(stdio_client(server_params))
    stdio, write = stdio_transport

    # Create an MCP client session
    session = await exit_stack.enter_async_context(ClientSession(stdio, write))
    await session.initialize()

    # List available tools (DÉCOUVERTE)
    response = await session.list_tools()
    print("\nConnected to server with tools:", [tool.name for tool in response.tools])
    return session


async def chat_loop(session):
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client,
        project_client.get_openai_client() as openai_client,
    ):
        # Get the mcp tools available from the server
        tools = (await session.list_tools()).tools

        # Build a function for each tool (wrapper async → session.call_tool)
        def make_tool_func(tool_name):
            async def tool_func(**kwargs):
                return await session.call_tool(tool_name, kwargs)
            tool_func.__name__ = tool_name
            return tool_func

        functions_dict = {tool.name: make_tool_func(tool.name) for tool in tools}

        # Create FunctionTool definitions for the agent (une par outil MCP découvert)
        mcp_function_tools = [
            FunctionTool(
                name=tool.name,
                description=tool.description,
                parameters={"type": "object", "properties": {}, "additionalProperties": False},
                strict=True,
            )
            for tool in tools
        ]

        # Create the agent
        agent = project_client.agents.create_version(
            agent_name="inventory-agent",
            definition=PromptAgentDefinition(
                model=model_deployment,
                instructions="""
                You are an inventory assistant. Here are some general guidelines:
                - Recommend restock if item inventory < 10  and weekly sales > 15
                - Recommend clearance if item inventory > 20 and weekly sales < 5
                """,
                tools=mcp_function_tools,
            ),
        )
        print(f"Agent créé : {agent.name} (version {agent.version})")

        try:
            conversation = openai_client.conversations.create()

            while True:
                user_input = input("\nEnter a prompt for the inventory agent. Use 'quit' to exit.\nUSER: ").strip()
                if user_input.lower() == "quit":
                    print("Exiting chat.")
                    break
                if not user_input:
                    continue

                input_list: ResponseInputParam = []   # remise à zéro à chaque tour

                openai_client.conversations.items.create(
                    conversation_id=conversation.id,
                    items=[{"type": "message", "role": "user", "content": user_input}],
                )

                response = openai_client.responses.create(
                    conversation=conversation.id,
                    extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
                    input=input_list,
                )
                if response.status == "failed":
                    print(f"Response failed: {response.error}")

                # Process function calls → exécutées via le client MCP
                for item in response.output:
                    if item.type == "function_call":
                        kwargs = json.loads(item.arguments)
                        print(f"  [outil MCP] {item.name}({kwargs})")
                        output = await functions_dict[item.name](**kwargs)
                        input_list.append(
                            FunctionCallOutput(
                                type="function_call_output",
                                call_id=item.call_id,
                                output=output.content[0].text,
                            )
                        )

                # Renvoi dans la MÊME conversation
                if input_list:
                    response = openai_client.responses.create(
                        conversation=conversation.id,
                        input=input_list,
                        extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
                    )
                print(f"AGENT: {response.output_text}")

        finally:
            project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
            print("Deleted inventory agent.")


async def main():
    exit_stack = AsyncExitStack()
    try:
        session = await connect_to_server(exit_stack)
        await chat_loop(session)
    finally:
        await exit_stack.aclose()


if __name__ == "__main__":
    asyncio.run(main())
