"""Valider un fichier JSONL de fine-tuning (format chat) AVANT de payer un entraînement."""
import json, sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else "data/train_sample.jsonl"
errors, systems, total_chars = [], Counter(), 0

with open(path, encoding="utf-8") as f:
    lines = [l for l in f if l.strip()]

for i, line in enumerate(lines, 1):
    try:
        ex = json.loads(line)                                  # 1 objet JSON par ligne
    except json.JSONDecodeError as e:
        errors.append(f"ligne {i} : JSON invalide ({e})"); continue
    msgs = ex.get("messages")
    if not isinstance(msgs, list) or not msgs:
        errors.append(f"ligne {i} : clé 'messages' absente ou vide"); continue
    roles = [m.get("role") for m in msgs]
    if "system" not in roles:
        errors.append(f"ligne {i} : pas de message system (précision moindre)")
    if roles[-1] != "assistant":
        errors.append(f"ligne {i} : doit se terminer par une réponse 'assistant' (= la cible à apprendre)")
    for m in msgs:
        if m.get("role") == "system":
            systems[m.get("content")] += 1
        total_chars += len(m.get("content") or "")

print(f"Exemples            : {len(lines)}")
print(f"Tokens estimés      : ~{total_chars // 4} (≈ 4 caractères/token)")
print(f"System messages différents : {len(systems)} (idéal : 1, le même qu'en production)")
if len(lines) < 100:
    print(f"⚠️  Seulement {len(lines)} exemples : Microsoft recommande au moins des centaines.")
print("\n" + ("\n".join("❌ " + e for e in errors) if errors else "✅ Format valide"))
