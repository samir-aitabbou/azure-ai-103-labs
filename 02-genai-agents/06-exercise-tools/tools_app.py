"""Exercice : agent de voyage avec file_search (brochures) + web_search (actualité)."""
import glob
from datetime import date
from _client import client, MODEL

INSTRUCTIONS = f"""Nous sommes le {date.today():%d/%m/%Y}.
Tu es un assistant de voyage de l'agence Margie's Travel.
Réponds aux questions sur les services de Margie's Travel à partir des brochures fournies.
Cherche sur le web pour les informations générales ou récentes sur les destinations.
Pour la météo ou l'actualité, utilise TOUJOURS la recherche web.
Réponds de façon concise."""

# 1. Vector store + upload de TOUS les PDF en un lot (file_batches)
print("Création du vector store et upload des brochures...")

vector_store = client.vector_stores.create(name="travel-brochures")

streams = [open(f, "rb") for f in glob.glob("brochures/*.pdf")]

if not streams:
    raise SystemExit("Aucun PDF trouvé dans brochures/")

batch = client.vector_stores.file_batches.upload_and_poll(
    vector_store_id=vector_store.id, files=streams
)

for s in streams:
    s.close()
    
print(f"Vector store prêt : {batch.file_counts.completed} fichiers indexés.")

TOOLS = [
    {"type": "file_search", "vector_store_ids": [vector_store.id]},
    {"type": "web_search"},
]

last_response_id = None
try:
    while True:
        prompt = input("\nToi (ou 'quit') : ")
        if not prompt.strip():
            continue
        if prompt.strip().lower() == "quit":
            break
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            input=prompt,
            previous_response_id=last_response_id,
            tools=TOOLS,
            max_output_tokens=500,
        )
        used = [it.type for it in response.output if it.type.endswith("_call")]
        print(f"   [outils utilisés : {used or 'aucun'} | tokens in : {response.usage.input_tokens}]")
        print("Assistant :", response.output_text)
        last_response_id = response.id
finally:
    # Nettoyage : vector store + fichiers (stockage facturé)
    files = client.vector_stores.files.list(vector_store_id=vector_store.id)
    for f in files:
        client.files.delete(f.id)
    client.vector_stores.delete(vector_store.id)
    print("\nNettoyage : vector store et fichiers supprimés.")
