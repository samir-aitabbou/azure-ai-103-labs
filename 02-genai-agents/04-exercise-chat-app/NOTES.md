# Exercice : Create a generative AI chat app

Contenu de l'exercice officiel DÉJÀ couvert dans :
- 01-chat-app/ (SDK OpenAI + endpoint Azure OpenAI + Entra ID)
- 02-responses-api/ (Responses, contexte, streaming, async)
- 03-chatcompletions-api/ (ChatCompletions)

## Ajout : chat complet — `chat_app.py`
Combine dans une seule boucle : Responses API + previous_response_id + streaming
+ validation de l'entrée.
- En streaming, l'ID pour le contexte se récupère sur l'événement `response.completed`.

## Points de l'exercice à retenir
- L'exercice utilise l'**Azure OpenAI endpoint** (PAS le project endpoint)
  car il passe par le SDK OpenAI.
- `az login --tenant <id>` si plusieurs annuaires (tenants).
- Async : penser à fermer les ressources (`await credential.close()`,
  et idéalement `await client.close()` — l'exercice oublie le client).
- ✅ Correction testée avec max_output_tokens=40 : message "[réponse coupée]" affiché
  ET contexte conservé au tour suivant (ID bien récupéré sur response.incomplete).
