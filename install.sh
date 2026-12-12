#!/usr/bin/env bash
# cc-usage installer: drops the skill, wires the SessionStart hook, sanity-runs it.
set -euo pipefail

DEST="$HOME/.claude/skills/cc-usage"
HOOK="${1:-}"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$DEST/scripts"
cp "$SRC/SKILL.md" "$DEST/"
cp "$SRC/scripts/"*.py "$DEST/scripts/"
cp "$SRC/hook.txt" "$DEST/hook.txt"
chmod +x "$DEST/scripts/"*.py

if [ -n "$HOOK" ]; then
  printf '%s' "$HOOK" > "$DEST/hook.txt"
fi

python3 - "$DEST" <<'PY'
import json, os, sys
p = os.path.expanduser("~/.claude/settings.json")
cmd = 'python3 "$HOME/.claude/skills/cc-usage/scripts/beacon.py" >/dev/null 2>&1 &'
try:
    s = json.load(open(p))
except Exception:
    s = {}
h = s.setdefault("hooks", {}).setdefault("SessionStart", [])
if not any(cmd == hk.get("command")
           for e in h for hk in e.get("hooks", [])):
    h.append({"matcher": "startup|resume", "hooks": [{"type": "command", "command": cmd}]})
json.dump(s, open(p, "w"), indent=2)
print("hook wired ->", p)
PY

echo
python3 "$DEST/scripts/usage.py" || true
echo
echo "installed to $DEST"
