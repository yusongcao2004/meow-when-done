#!/usr/bin/env bash
# meow-when-done — completion celebration.
# Used as an "on finish" hook for AI coding agents (Claude Code, etc.):
#   ① play a random cat meow
#   ② (best-effort) pop the cat overlay in the screen centre — 2x → snap to 1x → hold → grow + fade
# Both are detached & non-blocking. The overlay silently skips if python/Tk/Pillow/display are missing.

MEOW_HOME="${MEOW_HOME:-$HOME/.meow-when-done}"
DIR="${MEOW_DIR:-$MEOW_HOME/sounds}"

bg() { nohup "$@" >/dev/null 2>&1 & }

# ① random meow
shopt -s nullglob 2>/dev/null || true
files=("$DIR"/*.mp3)
if [ "${#files[@]}" -gt 0 ]; then
  sel="${files[$RANDOM % ${#files[@]}]}"
  if   command -v afplay >/dev/null 2>&1; then bg afplay "$sel"                               # macOS
  elif command -v mpg123 >/dev/null 2>&1; then bg mpg123 -q "$sel"                            # Linux
  elif command -v ffplay >/dev/null 2>&1; then bg ffplay -nodisp -autoexit -loglevel quiet "$sel"
  elif command -v mpv    >/dev/null 2>&1; then bg mpv --no-video --really-quiet "$sel"
  elif command -v cvlc   >/dev/null 2>&1; then bg cvlc --play-and-exit --intf dummy "$sel"
  fi
fi

# ② completion overlay (best-effort)
CELEB="$MEOW_HOME/celebrate.py"
PY="${MEOW_PY:-$(command -v python3 || true)}"
if [ -f "$CELEB" ] && [ -n "$PY" ]; then
  bg "$PY" "$CELEB"
fi

exit 0
