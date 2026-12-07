#!/usr/bin/env bash
# Scan the files staged for commit for anything that looks like a secret. Exit 1 if found.
cd "$(git rev-parse --show-toplevel)" || exit 2
files=$(git diff --cached --name-only --diff-filter=ACM | grep -v -i -E "\.(pdf|png|jpe?g|gif|webp|bmp|tiff?|wav|mp3|mp4|mkv|zip)$")
[ -z "$files" ] && { echo "Rien d'indexé."; exit 0; }
hits=0
check() { # $1 label, $2 regex
  local out
  out=$(echo "$files" | tr '\n' '\0' | xargs -0 grep -I -n -E "$2" -- 2>/dev/null | grep -v -E '<your-|your_|YOUR_|placeholder|-ft-[0-9a-f]{32}' | head -20)
  if [ -n "$out" ]; then echo "⚠ $1 :"; echo "$out" | cut -c1-160; hits=1; fi
}
check "Clé Azure (32 hex)"          '(^|[^0-9a-fA-F])[0-9a-f]{32}([^0-9a-fA-F]|$)'
check "Clé Azure (84 car. base64)"   '[A-Za-z0-9]{70,}[A-Za-z0-9+/]{0,14}={0,2}'
check "SAS (sig=)"                   '[?&]sig=[A-Za-z0-9%]+'
check "Chaîne de connexion storage"  'AccountKey=[^;< ]{20,}'
check "Token JWT / Bearer"           'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}'
check "Clé OpenAI/GitHub"            '(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'
if echo "$files" | grep -qE '(^|/)\.env$'; then echo "⚠ Un fichier .env est indexé !"; hits=1; fi
big=$(echo "$files" | while read -r f; do [ -f "$f" ] && [ "$(stat -c%s "$f")" -gt 50000000 ] && echo "$f"; done)
[ -n "$big" ] && { echo "⚠ Fichiers > 50 Mo :"; echo "$big"; hits=1; }
if [ $hits -eq 0 ]; then echo "✅ Aucun secret détecté dans $(echo "$files" | wc -l) fichiers."; else echo "❌ À corriger avant de committer."; fi
exit $hits
