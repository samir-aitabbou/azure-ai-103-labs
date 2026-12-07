"""Étape 2 : instructions (prompt système) + paramètres de génération."""
from _client import client, MODEL

INSTRUCTIONS = "Tu es un assistant créatif. Réponds en une seule phrase, en français."
PROMPT = "Invente un nom et un slogan pour une startup d'IA."

for temp in (0.0, 1.5):
    print(f"\n=== temperature = {temp} ===")
    for essai in range(2):  # 2 essais par température pour voir la variabilité
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,  # le "system prompt"
            input=PROMPT,
            temperature=temp,           # 0 = déterministe, 2 = très créatif
            max_output_tokens=60,       # longueur maximale de la réponse
        )
        print(f"Essai {essai + 1} : {response.output_text}")
