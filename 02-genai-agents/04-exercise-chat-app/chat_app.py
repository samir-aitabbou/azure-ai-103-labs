"""Chat complet : Responses API + contexte + streaming + validation."""
from _client import client, MODEL

INSTRUCTIONS = "Tu es un assistant IA utile qui répond aux questions de façon claire et concise."
last_response_id = None

print("Assistant : Pose ta question (ou tape 'quit' pour sortir)")
while True:
    user_input = input("\nToi : ")
    if not user_input.strip():
        continue
    if user_input.strip().lower() == "quit":
        print("Assistant : Au revoir !")
        break

    stream = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=user_input,
        previous_response_id=last_response_id,   # contexte
        stream=True,                              # affichage progressif
        max_output_tokens=300,
    )
    print("\nAssistant : ", end="")
    for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type in ("response.completed", "response.incomplete"):
            last_response_id = event.response.id  # ID récupéré en fin de flux
            if event.type == "response.incomplete":
                print("\n   [réponse coupée : limite de tokens atteinte]")
    print()
