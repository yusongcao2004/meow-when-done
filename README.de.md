# meow-when-done

[English](README.md) · [简体中文](README.zh-CN.md) · Deutsch

Den eigenen KI-Coding-Agent miauen lassen, wenn er fertig ist.

Jedes Mal, wenn der Agent (Claude Code, Codex, Cursor, …) eine Aufgabe abschließt, spielt er ein zufälliges Katzenmiauen ab. 30 kurze Clips, zufällig ausgewählt, damit es nie langweilig wird.

Anhören und installieren: https://yusongcao2004.github.io/meow-when-done/

## Schnellinstallation (Claude Code)

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/install.sh | bash
```

Danach Claude Code neu starten, damit der Hook geladen wird. Nach der nächsten abgeschlossenen Aufgabe ist ein Miauen zu hören.

Das Installationsskript:
1. lädt die 30 Miau-Clips nach `~/.meow-when-done/sounds/` herunter
2. installiert ein kleines Abspielskript `~/.meow-when-done/play-random-meow.sh`
3. fügt einen `Stop`-Hook zu `~/.claude/settings.json` hinzu (zusammengeführt – bestehende Hooks bleiben unberührt)

## Wie es funktioniert

Claude Code löst jedes Mal einen [`Stop`-Hook](https://code.claude.com/docs/en/hooks) aus, wenn der Agent mit seiner Antwort fertig ist. Der Hook startet das Abspielskript, das ein zufälliges `*.mp3` aus dem Sounds-Ordner auswählt und es losgelöst und nicht blockierend abspielt. Kein Daemon, keine Abhängigkeiten außer einem Audioplayer des Systems.

## Bonus: Katze als Pop-up auf dem Bildschirm

Wenn der Agent fertig ist, erscheint außerdem eine Katze in der Mitte des Bildschirms: Sie taucht in 2-facher Größe auf, springt auf 1-fach zusammen (0,17 s), bleibt stehen (0,67 s) und wächst dann beim Ausblenden wieder auf 2-fach (1 s). Dieser Teil ist Best-Effort – er braucht `python3` mit Tk und Pillow und wird stillschweigend übersprungen, wenn diese fehlen (das Miauen wird trotzdem abgespielt). Das Installationsskript legt `celebrate.png` und `celebrate.py` ab und versucht, Pillow einzurichten. Größe und Timing lassen sich in `celebrate.py` anpassen (`BASE`, `ENTER_MS`, `HOLD_MS`, `EXIT_MS`), oder `celebrate.png` wird durch ein eigenes Bild ersetzt.

## Andere Agents (Codex, Cursor, Gemini CLI, …)

Der Mechanismus ist unabhängig vom Agent: `~/.meow-when-done/play-random-meow.sh` beim „fertig“-Ereignis des Agents ausführen. Das Skript an den Hook für Abschluss oder Benachrichtigung anbinden, den das jeweilige Tool anbietet. Das Skript ist eigenständig und plattformübergreifend.

## Manuelle Einrichtung (ohne `python3` oder für eigene Agents)

Folgendes zu den `Stop`-Hooks in `~/.claude/settings.json` hinzufügen:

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

## Ein eigenes Paket aus einem eigenen Video machen

Ein Video voller Miauen der eigenen Katze? Mit dem mitgelieferten Tool [`cat-meow-extractor/`](cat-meow-extractor/) wird daraus ein Paket. Es findet jedes Miauen per Spektralanalyse (nicht nur über Stille), behält den vollständigen Ruf (Anfang und Ende) und exportiert ein MP3 pro Miauen, dazu ein markiertes Spektrogramm und eine `segments.txt`, die sich von Hand korrigieren lässt.

```bash
# needs: ffmpeg, python3, numpy, scipy   (Pillow optional, for the spectrogram)
python3 cat-meow-extractor/scripts/extract_cat_meows.py my-cat-video.mp4 --out my_meows
```

Danach die erzeugten `*.mp3` in den Sounds-Ordner legen – der Player nimmt sie automatisch auf, ohne Neustart:

```bash
cp my_meows/*.mp3 ~/.meow-when-done/sounds/
```

Nützliche Flags: `--threshold` (niedriger erfasst leisere Miauer), `--pad` (Sekunden für Anfang/Ende), `--join-gap` (durch kurze Pausen getrennte Rufe zusammenführen), `--segments corrected.tsv` (exakt von Hand gewählte Zeitstempel exportieren), `--normalize` (Lautstärke angleichen). Die vollständige Anleitung steht in [`cat-meow-extractor/SKILL.md`](cat-meow-extractor/SKILL.md).

Es ist auch als Codex-Skill verpackt (`$cat-meow-extractor`) – den Ordner zu den Codex-Skills legen und Codex bitten, vollständige Katzenmiauer aus einem Video zu extrahieren. Nicht nur Katzen: Jedes kurze `.mp3` funktioniert. Hundegebell, Drucklufthupen oder die eigene Stimme gehen genauso.

## Plattformübergreifende Wiedergabe

Der Player probiert der Reihe nach: `afplay` (macOS) → `mpg123` → `ffplay` → `mpv` → `cvlc` (Linux). Unter Linux einen davon installieren, falls keiner vorhanden ist.

## Deinstallation

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/uninstall.sh | bash
```

## Lizenz

- Code (Skripte, Seite): [MIT](LICENSE)
- Sounds (`sounds/*.mp3`): [CC0 1.0](sounds/LICENSE-CC0.txt) – gemeinfrei, für alles verwendbar.
