#!/usr/bin/env bash
# meow-when-done — play one random cat meow.
# Used as an "on finish" hook for AI coding agents (Claude Code, etc.).
# Picks a random *.mp3 from the sounds dir and plays it, detached & non-blocking.

DIR="${MEOW_DIR:-${MEOW_HOME:-$HOME/.meow-when-done}/sounds}"

shopt -s nullglob 2>/dev/null || true
files=("$DIR"/*.mp3)
[ "${#files[@]}" -eq 0 ] && exit 0

sel="${files[$RANDOM % ${#files[@]}]}"

play() { nohup "$@" >/dev/null 2>&1 & }

if   command -v afplay >/dev/null 2>&1; then play afplay "$sel"                              # macOS
elif command -v mpg123 >/dev/null 2>&1; then play mpg123 -q "$sel"                           # Linux
elif command -v ffplay >/dev/null 2>&1; then play ffplay -nodisp -autoexit -loglevel quiet "$sel"
elif command -v mpv    >/dev/null 2>&1; then play mpv --no-video --really-quiet "$sel"
elif command -v cvlc   >/dev/null 2>&1; then play cvlc --play-and-exit --intf dummy "$sel"
fi

exit 0
