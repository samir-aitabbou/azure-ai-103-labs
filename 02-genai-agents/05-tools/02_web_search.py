"""Outil web_search : le modèle cherche sur Internet avant de répondre."""
from _client import client, MODEL

QUESTION = "Qu'est-ce que Microsoft Foundry ? Réponds en 3 phrases."

try:
    response = client.responses.create(
        model=MODEL,
        instructions="Tu es un assistant. Utilise la recherche web quand une information récente est nécessaire. Cite tes sources.",
        input=QUESTION,
        tools=[{"type": "web_search"}],
        max_output_tokens=400,
    )
except Exception as ex:
    print("ERREUR :", ex)
    raise SystemExit(1)

print("=== Réponse finale ===")
print(response.output_text)

print("\n=== Ce qui s'est passé (response.output) ===")
for item in response.output:
    print(f"\n- type : {item.type}")
    if item.type == "web_search_call":
        action = getattr(item, "action", None)
        query = getattr(action, "query", None) if action else None
        print("  Requête de recherche :", query)
    if item.type == "message":
        for part in item.content:
            for ann in getattr(part, "annotations", []) or []:
                if ann.type == "url_citation":
                    print(f"  Source : {ann.title} → {ann.url}")

print("\nTokens :", response.usage.input_tokens, "in /", response.usage.output_tokens, "out")
