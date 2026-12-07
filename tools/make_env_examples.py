#!/usr/bin/env python3
"""Create a .env.example next to every .env (secrets blanked, endpoints genericized)."""
import re, sys
from pathlib import Path

SKIP = {"venv", "venv-lang", "venv-af", "venv-agents", "venv-a2a", ".venv", "labenv", ".git",
        "projet", "realtime-voice-agent-azure", "multilingual-messenger-azure", "node_modules"}
SECRET = re.compile(r"(KEY|SECRET|TOKEN|PASSWORD|PWD|SAS|CONNECTION|CONN_STR|SIG)", re.I)
URL = re.compile(r"https://([A-Za-z0-9-]+)\.")

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
count = 0
for env in sorted(root.rglob(".env")):
    if any(part in SKIP for part in env.relative_to(root).parts):
        continue
    out = []
    for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*(export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
        if not m:
            out.append(line)
            continue
        name, value = m.group(2), m.group(3).strip().strip('"').strip("'")
        if SECRET.search(name):
            value = f"<your-{name.lower().replace('_', '-')}>"
        elif URL.search(value):
            value = URL.sub("https://<your-resource>.", value, count=1)
        out.append(f"{name}={value}")
    (env.parent / ".env.example").write_text("\n".join(out) + "\n", encoding="utf-8")
    count += 1
    print(f"  {env.relative_to(root)}  ->  .env.example")
print(f"{count} fichier(s) .env.example créé(s)")
