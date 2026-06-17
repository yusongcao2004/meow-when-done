#!/usr/bin/env bash
# meow-when-done — uninstaller. Removes the player + sounds and the Claude Code Stop hook.
# Usage:  curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/uninstall.sh | bash
set -euo pipefail

MEOW_HOME="${MEOW_HOME:-$HOME/.meow-when-done}"
PLAYER="$MEOW_HOME/play-random-meow.sh"
CLAUDE_SETTINGS="$HOME/.claude/settings.json"

echo "🐱 meow-when-done — uninstalling..."

if [ -f "$CLAUDE_SETTINGS" ] && command -v python3 >/dev/null 2>&1; then
  python3 - "$CLAUDE_SETTINGS" "$PLAYER" <<'PY'
import json, sys, os, tempfile
path, player = sys.argv[1], sys.argv[2]
try:
    d = json.load(open(path))
except Exception:
    sys.exit(0)
hooks = d.get("hooks", {})
stop = hooks.get("Stop", [])
new = []
for g in stop:
    hs = [h for h in (g.get("hooks") or []) if h.get("command") != player]
    if hs:
        g["hooks"] = hs
        new.append(g)
if stop != new:
    if new:
        hooks["Stop"] = new
    else:
        hooks.pop("Stop", None)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(fd, "w") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    print("  removed Claude Code Stop hook")
PY
fi

rm -rf "$MEOW_HOME"
echo "✅ Uninstalled. Restart Claude Code to unload the hook."
