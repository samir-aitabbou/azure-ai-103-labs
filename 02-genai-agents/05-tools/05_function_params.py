"""Outil function AVEC paramètres : le modèle remplit les arguments, ton code valide."""
import json
from _client import client, MODEL

# "Base de données" interne (simulée)
PLAFONDS = {
    "taxi":     {"defaut": 42},
    "dejeuner": {"defaut": 25},
    "diner":    {"defaut": 38},
    "hotel":    {"paris": 160, "defaut": 110},
}

def get_plafond(categorie: str, ville: str) -> str:
    if categorie not in PLAFONDS:                    # validation : ne jamais faire confiance
        return json.dumps({"erreur": f"catégorie inconnue : {categorie}"})
    regles = PLAFONDS[categorie]
    montant = regles.get(ville.strip().lower(), regles["defaut"])
    return json.dumps({"categorie": categorie, "ville": ville, "plafond_euros": montant})

TOOLS = [{
    "type": "function",
    "name": "get_plafond",
    "description": "Renvoie le plafond de remboursement (en euros) d'une dépense professionnelle.",
    "parameters": {                                   # schéma JSON des arguments
        "type": "object",
        "properties": {
            "categorie": {"type": "string",
                          "enum": ["taxi", "dejeuner", "diner", "hotel"],
                          "description": "Type de dépense"},
            "ville": {"type": "string",
                      "description": "Ville de la dépense, ex. Paris, Lyon"},
        },
        "required": ["categorie", "ville"],
        "additionalProperties": False,
    },
    "strict": True,                                   # respect exact du schéma
}]

messages = [{"role": "developer", "content":
             "Tu aides les employés sur les notes de frais. Utilise get_plafond pour tout montant."}]

while True:
    prompt = input("\nToi (ou 'quit') : ")
    if not prompt.strip():
        continue
    if prompt.strip().lower() == "quit":
        break
    messages.append({"role": "user", "content": prompt})

    response = client.responses.create(model=MODEL, input=messages, tools=TOOLS)
    messages += response.output

    calls = [it for it in response.output if it.type == "function_call"]
    for call in calls:
        args = json.loads(call.arguments)             # texte JSON → dict Python
        print(f"   [demande : {call.name}({args})]")
        result = get_plafond(**args)
        print(f"   [résultat : {result}]")
        messages.append({"type": "function_call_output",
                         "call_id": call.call_id, "output": result})
    if calls:
        response = client.responses.create(model=MODEL, input=messages, tools=TOOLS)
        messages += response.output

    print("Assistant :", response.output_text)
