"""Complète les 4 fichiers du lab A2A aux emplacements des commentaires (sans doublon si relancé)."""
from pathlib import Path

def insert_after(path, marker, code):
    p = Path(path); s = p.read_text()
    if marker in s and s.split(marker, 1)[1].startswith(code):
        print(f"{path}: déjà fait ({marker.strip()})"); return
    assert s.count(marker) == 1, f"{path}: marqueur introuvable/ambigu : {marker!r}"
    p.write_text(s.replace(marker, marker + code, 1)); print(f"{path}: OK  ({marker.strip()})")

# 1) agent_definitions.py — agent titre, skill, carte
insert_after("agent_definitions.py", "    # Create the title agent\n",
'    return Agent(client=client, name="TitleAgent", instructions=TITLE_INSTRUCTIONS)\n')
insert_after("agent_definitions.py", "    # Define the agent skill\n",
'''    skill = AgentSkill(
        id="generate_blog_title",
        name="Generate Blog Title",
        description="Generates a blog title based on a topic.",
        tags=["title", "agent-framework"],
        examples=["Give me a title for a post about remote agents."],
    )
''')
insert_after("agent_definitions.py", "    # Create the agent card\n",
'''    return AgentCard(
        name="TitleAgent",
        description="Generates a catchy blog post title for a given topic.",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=_CAPABILITIES,
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")],
        skills=[skill],
    )
''')

# 2) a2a_server.py — routes carte + JSON-RPC
insert_after("a2a_server.py", "            # Serve the agent card so other agents can discover this one\n",
"            *create_agent_card_routes(agent_card),\n")
insert_after("a2a_server.py", "            # Accept A2A messages (JSON-RPC) and pass them to the request handler\n",
'            *create_jsonrpc_routes(request_handler, "/"),\n')

# 3) agent_executor.py — conversion, exécution en streaming, fin de tâche
insert_after("agent_executor.py", "            # Convert the A2A message into arguments for the Agent Framework agent\n",
"            run = a2a_to_run(context.message, stream=True)\n")
insert_after("agent_executor.py", "            # Run the agent and stream each update back to the caller as an A2A artifact\n",
'            stream = agent.run(run["messages"], session=session, options=run["options"], stream=True)\n')
insert_after("agent_executor.py", "            # Mark the task as complete\n",
"            await updater.complete()\n")

# 4) routing_client.py — découverte, connexion, outil
insert_after("routing_client.py", "                # Discover the remote agent by fetching its agent card\n",
"                card = await A2ACardResolver(httpx_client=http_client, base_url=url).get_agent_card()\n")
insert_after("routing_client.py", "                # Connect to the remote agent over A2A\n",
'''                remote = await stack.enter_async_context(
                    A2AAgent(name=card.name, description=card.description, agent_card=card, url=url)
                )
''')
insert_after("routing_client.py", "                # Give the routing agent the remote agent as a tool it can call\n",
"                tools.append(remote.as_tool())\n")
