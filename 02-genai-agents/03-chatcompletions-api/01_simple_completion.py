"""Étape 1 : completion simple + structure de l'objet."""
from _client import client, MODEL

completion = client.chat.completions.create(
    model=MODEL,                         # nom du DÉPLOIEMENT
    messages=[                           # une LISTE de messages, pas un "input"
        {"role": "system", "content": "Tu es un assistant utile. Réponds en 1 phrase."},
        {"role": "user", "content": "Quand Microsoft a-t-il été fondé ?"},
    ],
    max_completion_tokens=60,            # équivalent de max_output_tokens
)

print("Texte          :", completion.choices[0].message.content)
print("Rôle           :", completion.choices[0].message.role)
print("Fin            :", completion.choices[0].finish_reason)
print("ID             :", completion.id)
print("Modèle         :", completion.model)
print("Tokens prompt  :", completion.usage.prompt_tokens)
print("Tokens réponse :", completion.usage.completion_tokens)
print("Tokens total   :", completion.usage.total_tokens)
