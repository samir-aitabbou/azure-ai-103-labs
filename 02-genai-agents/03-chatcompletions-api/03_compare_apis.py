"""Étape 3 : même requête avec Responses et ChatCompletions."""
import time
from _client import client, MODEL

SYSTEM = "Tu es un assistant concis. Réponds en 1 phrase."
PROMPT = "Qu'est-ce qu'une API REST ?"

# --- Responses API ---
t = time.time()
r = client.responses.create(
    model=MODEL,
    instructions=SYSTEM,                 # prompt système = paramètre
    input=PROMPT,
    max_output_tokens=80,
)
t_resp = time.time() - t

# --- ChatCompletions API ---
t = time.time()
c = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": SYSTEM},   # prompt système = message
        {"role": "user", "content": PROMPT},
    ],
    max_completion_tokens=80,
)
t_chat = time.time() - t

print("=== Responses ===")
print("Texte  :", r.output_text)
print("ID     :", r.id)
print(f"Tokens : {r.usage.input_tokens} in / {r.usage.output_tokens} out — {t_resp:.2f} s")

print("\n=== ChatCompletions ===")
print("Texte  :", c.choices[0].message.content)
print("ID     :", c.id)
print(f"Tokens : {c.usage.prompt_tokens} in / {c.usage.completion_tokens} out — {t_chat:.2f} s")
