# 🐱 meow-when-done

**Make your AI coding agent meow when it finishes.**

Every time your agent (Claude Code, Codex, Cursor, …) finishes a task, it plays a random cat meow. 30 short clips, picked at random, so it never gets old.

🔊 **Listen + install:** https://yusongcao2004.github.io/meow-when-done/

---

## Quick install (Claude Code)

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/install.sh | bash
```

Then **restart Claude Code** so the hook loads. That's it — finish a task and you'll hear a meow. 🐾

The installer:
1. downloads the 30 meows to `~/.meow-when-done/sounds/`
2. installs a tiny player script `~/.meow-when-done/play-random-meow.sh`
3. adds a `Stop` hook to `~/.claude/settings.json` (merged — it won't touch your existing hooks)

## How it works

Claude Code fires a [`Stop` hook](https://code.claude.com/docs/en/hooks) every time the agent finishes responding. The hook runs the player script, which picks a random `*.mp3` from the sounds folder and plays it (detached, non-blocking). No daemon, no dependencies beyond a system audio player.

## Other agents (Codex, Cursor, Gemini CLI, …)

The mechanism is agent-agnostic: **run `~/.meow-when-done/play-random-meow.sh` on your agent's "finished" event.** Wire it into whatever on-completion / notification hook your tool exposes. The script is self-contained and cross-platform.

## Manual setup (no `python3`, or custom agent)

Add this to the `Stop` hooks in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      { "matcher": "", "hooks": [
        { "type": "command", "command": "/ABSOLUTE/PATH/.meow-when-done/play-random-meow.sh", "async": true, "timeout": 5 }
      ] }
    ]
  }
}
```

## Make your own meow pack

The clips here were cut from a single cat-meow video. To build your own pack from any video with multiple meows:

1. Take a video/audio file containing several meows.
2. Split it into individual clips at each meow (by silence, or by hand-picked timestamps), e.g. with `ffmpeg`:
   ```bash
   ffmpeg -i source.mp4 -ss 00:00:01.45 -to 00:00:03.25 -vn -acodec libmp3lame -b:a 192k meow-02.mp3
   ```
3. Drop the resulting `*.mp3` files into `~/.meow-when-done/sounds/` — the player picks them up automatically, no restart needed.

(Any short `.mp3` works — swap in dog barks, airhorns, or your own voice.)

## Cross-platform playback

The player tries, in order: `afplay` (macOS) → `mpg123` → `ffplay` → `mpv` → `cvlc` (Linux). Install any one of those on Linux if you don't have it.

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/uninstall.sh | bash
```

## License

- **Code** (scripts, page): [MIT](LICENSE)
- **Sounds** (`sounds/*.mp3`): [CC0 1.0](sounds/LICENSE-CC0.txt) — public domain, use them for anything.

Enjoy the meows. 🐱
