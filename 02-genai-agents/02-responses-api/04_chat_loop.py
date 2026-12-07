"""Étape 4 : chat interactif en boucle avec previous_response_id."""
from _client import client, MODEL

INSTRUCTIONS = "Tu expliques la technologie simplement, en 3 phrases maximum. Si tu ne connais pas une personne ou un fait avec certitude, dis-le clairement au lieu d inventer."

last_response_id = None
tour = 0

print("Assistant : Pose ta question (ou tape 'quit' pour sortir)")
while True:
    user_input = input("\nToi : ")
    if not user_input.strip():
        continue
    if user_input.strip().lower() == "quit":
        print("Assistant : Au revoir !")
        break

    response = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=user_input,
        previous_response_id=last_response_id,
        max_output_tokens=150,
    )
    tour += 1
    print("\nAssistant :", response.output_text)
    print(f"   [tour {tour} - tokens in : {response.usage.input_tokens}]")

    last_response_id = response.id
