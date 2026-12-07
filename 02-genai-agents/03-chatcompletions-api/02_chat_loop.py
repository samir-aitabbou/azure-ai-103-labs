"""Étape 2 : chat en boucle, historique géré manuellement."""
from _client import client, MODEL

messages = [
    {"role": "system", "content": "Tu es un assistant utile. Réponds en 2 phrases maximum."}
]

print("Assistant : Pose ta question (ou tape 'quit' pour sortir)")
while True:
    user_input = input("\nToi : ")
    if not user_input.strip():
        continue
    if user_input.strip().lower() == "quit":
        print("Assistant : Au revoir !")
        break

    messages.append({"role": "user", "content": user_input})        # 1. ajouter la question

    completion = client.chat.completions.create(
        model=MODEL,
        messages=messages,                                           # 2. envoyer TOUT l'historique
        max_completion_tokens=120,
    )
    answer = completion.choices[0].message.content
    print("\nAssistant :", answer)
    print(f"   [messages envoyés : {len(messages)} - tokens prompt : {completion.usage.prompt_tokens}]")

    messages.append({"role": "assistant", "content": answer})        # 3. ajouter la réponse
