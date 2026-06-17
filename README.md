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

## Bonus: on-screen cat popup 🐱

When it finishes, the cat also pops up in the centre of your screen — appears at 2×, snaps down to 1× (0.17s), holds (0.67s), then grows back to 2× while fading out (1s). This part is **best-effort**: it needs `python3` with Tk and Pillow, and silently skips if they're missing (the meow still plays). The installer drops in `celebrate.png` + `celebrate.py` and tries to set Pillow up for you. Tune the size/timing in `celebrate.py` (`BASE`, `ENTER_MS`, `HOLD_MS`, `EXIT_MS`), or swap `celebrate.png` for your own image.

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

## Make your own pack — from your own video 🎬

Got a video full of *your* cat's meows? Turn it into a pack with the included
**[`cat-meow-extractor/`](cat-meow-extractor/)** tool. It finds each meow by spectral analysis
(not just silence), keeps the *complete* call (lead-in + tail), and exports one MP3 per meow —
plus a marked spectrogram and a `segments.txt` you can hand-correct.

```bash
# needs: ffmpeg, python3, numpy, scipy   (Pillow optional, for the spectrogram)
python3 cat-meow-extractor/scripts/extract_cat_meows.py my-cat-video.mp4 --out my_meows
```

Then drop the resulting `*.mp3` into your sounds folder — the player picks them up automatically,
no restart needed:

```bash
cp my_meows/*.mp3 ~/.meow-when-done/sounds/
```

Useful flags: `--threshold` (lower = catch fainter meows), `--pad` (lead-in/tail seconds),
`--join-gap` (merge calls split by short pauses), `--segments corrected.tsv` (export exact
hand-picked timestamps), `--normalize` (even out loudness). See
[`cat-meow-extractor/SKILL.md`](cat-meow-extractor/SKILL.md) for the full guide.

> It's also packaged as a **Codex skill** (`$cat-meow-extractor`) — drop the folder into your
> Codex skills and ask it to "extract complete cat meows from this video."

(Not just cats — any short `.mp3` works. Swap in dog barks, airhorns, or your own voice.)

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
