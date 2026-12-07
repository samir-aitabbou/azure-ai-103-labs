"""Étape 5 : historique géré manuellement + récupération d'une réponse par ID."""
from _client import client, MODEL

# --- Partie A : historique manuel ---
history = [
    {"type": "message", "role": "user", "content": "Qu'est-ce que le machine learning ? En 2 phrases."}
]

r1 = client.responses.create(model=MODEL, input=history, max_output_tokens=100)
print("Tour 1 :", r1.output_text)

history += r1.output   # on ajoute la réponse de l'assistant à l'historique
history.append({"type": "message", "role": "user", "content": "Donne un exemple en 1 phrase."})

r2 = client.responses.create(model=MODEL, input=history, max_output_tokens=100)
print("\nTour 2 :", r2.output_text)
print("Messages dans l'historique envoyé :", len(history))

# --- Partie B : récupérer une réponse passée par son ID ---
print("\n--- retrieve ---")
ancienne = client.responses.retrieve(r1.id)
print("ID récupéré :", ancienne.id)
print("Texte       :", ancienne.output_text)
