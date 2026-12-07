"""Étape 6 : streaming des réponses (affichage progressif)."""
import time
from _client import client, MODEL

start = time.time()
first_token_time = None
response_id = None

stream = client.responses.create(
    model=MODEL,
    input="Écris une courte histoire (5 phrases) sur un robot qui apprend à peindre.",
    max_output_tokens=250,
    stream=True,                      # <- active le streaming
)

for event in stream:
    if event.type == "response.output_text.delta":     # un morceau de texte
        if first_token_time is None:
            first_token_time = time.time() - start
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":            # fin du flux
        response_id = event.response.id

total = time.time() - start
print(f"\n\nPremier mot après : {first_token_time:.2f} s")
print(f"Réponse complète après : {total:.2f} s")
print("ID de la réponse :", response_id)
