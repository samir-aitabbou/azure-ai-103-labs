"""Outil code_interpreter : le modèle écrit ET exécute du Python dans un bac à sable."""
from _client import client, MODEL

response = client.responses.create(
    model=MODEL,
    instructions="Tu es un assistant. Utilise l'outil python pour tout calcul mathématique.",
    input="Combien font 987654321 × 123456789 ? Et quelle est la racine carrée du résultat ?",
    tools=[{"type": "code_interpreter", "container": {"type": "auto"}}],
    max_output_tokens=300,
)

print("=== Réponse finale ===")
print(response.output_text)

print("\n=== Ce qui s'est passé (response.output) ===")
for item in response.output:
    print(f"\n- type : {item.type}")
    if item.type == "code_interpreter_call":
        print("  Code exécuté par le modèle :")
        print("  " + item.code.replace("\n", "\n  "))

print("\nTokens :", response.usage.input_tokens, "in /", response.usage.output_tokens, "out")
