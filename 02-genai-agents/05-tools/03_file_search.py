"""Outil file_search : RAG géré par Azure (vector store + recherche sémantique)."""
from _client import client, MODEL

# 1. Créer un vector store et y indexer le document
vector_store = client.vector_stores.create(name="politique-frais")
with open("docs/politique_frais.md", "rb") as f:
    vs_file = client.vector_stores.files.upload_and_poll(
        vector_store_id=vector_store.id, file=f
    )
print("Vector store :", vector_store.id, "| statut indexation :", vs_file.status)

QUESTIONS = [
    "Quel est le montant maximum remboursé pour un taxi, et à quelles conditions ?",  # dans le doc
    "Combien est remboursé un abonnement de salle de sport ?",                       # PAS dans le doc
]

try:
    for q in QUESTIONS:
        response = client.responses.create(
            model=MODEL,
            instructions=("Tu réponds uniquement à partir de la politique de frais fournie. "
                          "Si l'information n'y figure pas, dis-le clairement."),
            input=q,
            tools=[{"type": "file_search", "vector_store_ids": [vector_store.id]}],
            include=["file_search_call.results"],   # pour voir les passages retrouvés
            max_output_tokens=200,
        )
        print("\n" + "=" * 60)
        print("Q :", q)
        print("R :", response.output_text)
        for item in response.output:
            if item.type == "file_search_call":
                print("  Requêtes du modèle :", item.queries)
                for r in (item.results or [])[:2]:
                    print(f"  Passage (score {r.score:.2f}) : {r.text[:100]!r}...")
        print("  Tokens in :", response.usage.input_tokens)
finally:
    # 3. Nettoyage : supprimer le vector store et le fichier (facturés tant qu'ils existent)
    client.vector_stores.delete(vector_store.id)
    client.files.delete(vs_file.id)
    print("\nNettoyage : vector store et fichier supprimés.")
