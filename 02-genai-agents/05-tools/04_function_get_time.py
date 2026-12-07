"""Outil function sans paramètres : le modèle DEMANDE, ton code EXÉCUTE."""
import time
from _client import client, MODEL

def get_time():
    return f"Il est {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())}"

TOOLS = [{
    "type": "function",
    "name": "get_time",
    "description": "Donne la date et l'heure actuelles",
}]

messages = [{"role": "developer", "content": "Tu es un assistant qui fournit des informations."}]

while True:
    prompt = input("\nToi (ou 'quit') : ")
    if not prompt.strip():
        continue
    if prompt.strip().lower() == "quit":
        break
    messages.append({"role": "user", "content": prompt})

    # Appel 1 : le modèle répond OU demande un outil
    response = client.responses.create(model=MODEL, input=messages, tools=TOOLS)
    messages += response.output

    calls = [it for it in response.output if it.type == "function_call"]
    if calls:
        for call in calls:
            print(f"   [le modèle demande : {call.name}()  call_id={call.call_id}]")
            result = get_time() if call.name == "get_time" else "Erreur : fonction inconnue"
            print(f"   [ton code exécute → {result}]")
            messages.append({"type": "function_call_output",
                             "call_id": call.call_id, "output": result})
        # Appel 2 : le modèle formule la réponse avec le(s) résultat(s)
        response = client.responses.create(model=MODEL, input=messages, tools=TOOLS)
        messages += response.output
        print("   [2e appel au modèle avec le résultat]")
    else:
        print("   [pas d'outil : réponse directe]")

    print("Assistant :", response.output_text)
