"""Étape 3 : conversation multi-tours avec previous_response_id."""
from _client import client, MODEL

INSTRUCTIONS = "Tu expliques la technologie simplement. Réponds en 2 phrases maximum."

# Tour 1
r1 = client.responses.create(
    model=MODEL,
    instructions=INSTRUCTIONS,
    input="Qu'est-ce que le machine learning ?",
    max_output_tokens=100,
)
print("Tour 1 :", r1.output_text)
print("   (id =", r1.id, ")")

# Tour 2 SANS contexte : le modèle ne sait pas de quoi on parle
r2_sans = client.responses.create(
    model=MODEL,
    instructions=INSTRUCTIONS,
    input="Peux-tu me donner un exemple ?",
    max_output_tokens=100,
)
print("\nTour 2 SANS previous_response_id :", r2_sans.output_text)

# Tour 2 AVEC contexte : on chaîne à la réponse 1
r2_avec = client.responses.create(
    model=MODEL,
    instructions=INSTRUCTIONS,
    input="Peux-tu me donner un exemple ?",
    previous_response_id=r1.id,   # <- le lien avec le tour précédent
    max_output_tokens=100,
)
print("\nTour 2 AVEC previous_response_id :", r2_avec.output_text)

# Comparaison des tokens d'entrée
print("\nTokens in — sans contexte :", r2_sans.usage.input_tokens)
print("Tokens in — avec contexte :", r2_avec.usage.input_tokens)
