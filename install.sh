#!/usr/bin/env bash
# meow-when-done — installer
# Makes your AI coding agent play a random cat meow every time it finishes.
# Usage:  curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/install.sh | bash
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main"
MEOW_HOME="${MEOW_HOME:-$HOME/.meow-when-done}"
SOUND_DIR="$MEOW_HOME/sounds"
PLAYER="$MEOW_HOME/play-random-meow.sh"
CLAUDE_SETTINGS="$HOME/.claude/settings.json"

echo "🐱 meow-when-done — installing..."

# 1) sounds
mkdir -p "$SOUND_DIR"
tmpzip="$(mktemp)"
echo "→ downloading meows..."
curl -fsSL "$REPO_RAW/meows.zip" -o "$tmpzip"
unzip -oq "$tmpzip" -d "$SOUND_DIR"
rm -f "$tmpzip"
echo "  $(ls "$SOUND_DIR"/*.mp3 2>/dev/null | wc -l | tr -d ' ') meows → $SOUND_DIR"

# 2) player
echo "→ installing player script..."
curl -fsSL "$REPO_RAW/scripts/play-random-meow.sh" -o "$PLAYER"
chmod +x "$PLAYER"

# 2b) completion overlay (optional eye-candy: pops the cat on screen — best-effort)
echo "→ installing completion overlay..."
curl -fsSL "$REPO_RAW/celebrate.png"        -o "$MEOW_HOME/celebrate.png" || true
curl -fsSL "$REPO_RAW/scripts/celebrate.py" -o "$MEOW_HOME/celebrate.py"  || true
if command -v python3 >/dev/null 2>&1; then
  if ! python3 -c "import PIL, tkinter" >/dev/null 2>&1; then
    if python3 -m pip install --user --quiet Pillow >/dev/null 2>&1; then
      echo "  installed Pillow for the overlay"
    else
      echo "  (overlay needs python3 + Tk + Pillow — skipping; the meow sound still works)"
    fi
  fi
fi

# 3) Claude Code Stop hook (merged, idempotent — won't touch your other hooks)
if command -v python3 >/dev/null 2>&1; then
  mkdir -p "$HOME/.claude"
  [ -f "$CLAUDE_SETTINGS" ] || echo '{}' > "$CLAUDE_SETTINGS"
  python3 - "$CLAUDE_SETTINGS" "$PLAYER" <<'PY'
import json, sys, os, tempfile
path, player = sys.argv[1], sys.argv[2]
try:
    d = json.load(open(path))
    if not isinstance(d, dict): d = {}
except Exception:
    d = {}
stop = d.setdefault("hooks", {}).setdefault("Stop", [])
present = any(h.get("command") == player for g in stop for h in (g.get("hooks") or []))
if present:
    print("  Claude Code Stop hook already present")
else:
    stop.append({"matcher": "", "hooks": [{"type": "command", "command": player, "async": True, "timeout": 5}]})
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(fd, "w") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    print("  Claude Code Stop hook installed")
PY
else
  echo "  ⚠️  python3 not found — skipped Claude Code hook. See README 'Manual setup'."
fi

cat <<EOF

✅ Done! When your agent finishes: a random meow 🔊 + the cat pops up on screen 🐱
   • Test now:        "$PLAYER"
   • Claude Code:     restart your session so the hook loads
   • Overlay:         best-effort, needs python3 + Tk + Pillow (sound works regardless)
   • Other agents:    point your "on finish" hook at the player script above
   • Uninstall:       curl -fsSL $REPO_RAW/uninstall.sh | bash
EOF
