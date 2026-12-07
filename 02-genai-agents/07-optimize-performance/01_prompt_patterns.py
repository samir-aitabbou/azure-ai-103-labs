"""Comparer les patterns de prompt engineering sur des cas concrets."""
from _client import client, MODEL

def ask(input, instructions=None, max_tokens=150):
    r = client.responses.create(model=MODEL, instructions=instructions, input=input,
                                temperature=0, max_output_tokens=max_tokens)
    return r.output_text.strip(), r.usage.input_tokens

def titre(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)

# ---------- A. Zero-shot vs Few-shot ----------
titre("A. ZERO-SHOT vs FEW-SHOT (classification de messages clients)")
MESSAGES = ["Puis-je être remboursé pour mon excursion annulée ?",
            "Il fait quel temps à Bali en mars ?",
            "Je voudrais décaler mon vol pour Rome à jeudi."]
EXEMPLES = """Message : "Je dois changer mon vol pour Rome"
Catégorie : Modification de réservation

Message : "Quel temps fait-il à Bali en mars ?"
Catégorie : Information voyage

Message : "Je veux un remboursement pour ma visite annulée"
Catégorie : Remboursement
"""
for m in MESSAGES:
    zero, t0 = ask(f'Classe ce message client : "{m}"')
    few, t1 = ask(f'Classe les messages clients.\n\n{EXEMPLES}\nMessage : "{m}"\nCatégorie :')
    print(f"\nMessage   : {m}")
    print(f"Zero-shot : {zero[:120]!r}  ({t0} tokens in)")
    print(f"Few-shot  : {few!r}  ({t1} tokens in)")

# ---------- B. Persona ----------
titre("B. SANS PERSONA vs AVEC PERSONA")
q = "Décris un logiciel CRM en une phrase."
print("Sans :", ask(q)[0])
print("Avec :", ask(q, "Tu es un professionnel du marketing expérimenté qui écrit pour des clients techniques.")[0])

# ---------- C. Format (template de sortie) ----------
titre("C. SANS FORMAT vs AVEC FORMAT")
q = "Recommande un hôtel familial à Lisbonne."
print("Sans format :\n", ask(q, max_tokens=120)[0])
fmt = """Formate le résultat exactement ainsi :
- Nom :
- Quartier :
- Étoiles :
- Prix par nuit :"""
print("\nAvec format :\n", ask(f"{q}\n\n---\n{fmt}")[0])   # '---' = délimiteur

# ---------- D. Chain of thought ----------
titre("D. RÉPONSE DIRECTE vs CHAIN OF THOUGHT")
pb = ("Famille de 4, 3 nuits. Hôtel A : chambre 2 pers à 120 €/nuit + chambre supplémentaire "
      "à 80 €/nuit. Hôtel B : chambre familiale 4 pers à 190 €/nuit. Lequel est le moins cher ?")
print("Direct :", ask(pb + " Réponds uniquement par A ou B.", max_tokens=16)[0])
print("\nChain of thought :\n", ask(pb + " Raisonne étape par étape : coût par nuit, puis total, puis compare.", max_tokens=250)[0])
