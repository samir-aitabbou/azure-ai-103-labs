"""Étape 1 : réponse simple + structure de l'objet response."""
from _client import client, MODEL

response = client.responses.create(
    model=MODEL,                      # nom du DÉPLOIEMENT
    input="Qu'est-ce que Microsoft Foundry ? Réponds en 2 phrases.",
    max_output_tokens=150,            # limite pour économiser
)

print("Texte      :", response.output_text)   # le texte généré
print("ID         :", response.id)            # identifiant unique (resp_...)
print("Statut     :", response.status)        # ex. "completed"
print("Modèle     :", response.model)         # modèle utilisé
print("Tokens in  :", response.usage.input_tokens)
print("Tokens out :", response.usage.output_tokens)
print("Tokens tot :", response.usage.total_tokens)
