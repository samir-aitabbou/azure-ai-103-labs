"""RAG fait main : embeddings + similarité cosinus + retrieve / augment / generate."""
import os
import numpy as np
from _client import client, MODEL

EMBED = os.environ["EMBED_DEPLOYMENT"]

def embed(texts):
    r = client.embeddings.create(model=EMBED, input=texts)
    return np.array([d.embedding for d in r.data])

def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

# ---------- A. Embeddings et similarité ----------
print("=== A. Embeddings et similarité cosinus ===")
phrases = ["Les enfants jouaient joyeusement dans le parc.",
           "Les gamins couraient gaiement sur l'aire de jeux.",
           "Le taux d'intérêt de la banque centrale a augmenté."]
v = embed(phrases)
print("Dimension d'un vecteur :", v.shape[1])
print(f"Phrase 1 vs 2 (même sens, mots différents) : {cosine(v[0], v[1]):.3f}")
print(f"Phrase 1 vs 3 (sujet sans rapport)          : {cosine(v[0], v[2]):.3f}")

# ---------- B. RAG ----------
CATALOGUE = [
    "Hôtel Azur Belém (Lisbonne, Belém) : 4 étoiles, chambres familiales 4 personnes, club enfants, 145 €/nuit.",
    "Casa Alfama Boutique (Lisbonne, Alfama) : 3 étoiles, réservé aux adultes, terrasse avec vue, 110 €/nuit.",
    "Lisboa Kids Resort (Lisbonne, Parque das Nações) : 4 étoiles, piscine enfants, navette gratuite, 168 €/nuit.",
    "Hôtel Seine Rive Gauche (Paris, 6e) : 4 étoiles, chambres doubles uniquement, 210 €/nuit.",
    "Margie's Riad (Marrakech, Médina) : 5 étoiles, hammam, petit-déjeuner inclus, 190 €/nuit.",
]
QUESTION = "Quel hôtel familial proposez-vous à Lisbonne, et à quel prix ?"

print("\n=== B. SANS grounding ===")
r = client.responses.create(model=MODEL, input=QUESTION, temperature=0, max_output_tokens=120,
                            instructions="Tu es un conseiller de l'agence Margie's Travel.")
print(r.output_text)

print("\n=== B. AVEC grounding (RAG) ===")
# 1. RETRIEVE : embedding de la question, comparaison avec chaque document
doc_vecs = embed(CATALOGUE)
q_vec = embed([QUESTION])[0]
scores = sorted(((cosine(q_vec, d), doc) for d, doc in zip(doc_vecs, CATALOGUE)), reverse=True)
for s, doc in scores:
    print(f"  score {s:.3f} | {doc[:60]}...")
top_k = [doc for _, doc in scores[:2]]

# 2. AUGMENT : injecter les documents trouvés dans le message système
context = "\n".join(f"- {d}" for d in top_k)
system = ("Tu es un conseiller de l'agence Margie's Travel. Réponds UNIQUEMENT à partir "
          "des données ci-dessous. Si l'information n'y est pas, dis-le.\n---\n" + context)

# 3. GENERATE
r = client.responses.create(model=MODEL, temperature=0, max_output_tokens=150,
                            input=[{"role": "system", "content": system},
                                   {"role": "user", "content": QUESTION}])
print("\nRéponse :", r.output_text)
