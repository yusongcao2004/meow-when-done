---
name: cat-meow-extractor
description: Extract complete cat meow clips from video or audio files into batch MP3 files. Use when Codex needs to locate intermittent cat vocalizations, preserve full meow tails rather than fixed one-second cuts, create marked spectrograms for manual QA, or re-export clips from a corrected start/end time manifest.
---

# Cat Meow Extractor

## Workflow

Use this skill for media where the user wants every cat call exported as separate MP3 files.
Prefer complete vocalizations over fixed-length clips. Allow slight overlap between adjacent
clips when calls happen close together.

1. Inspect the media with `ffprobe` to confirm duration and audio stream.
2. Run `scripts/extract_cat_meows.py` on the source file into a new output folder.
3. Inspect `spectrogram_marked.png` and `segments.txt`.
4. If any meow is cut short, merged poorly, or missed, edit a copy of `segments.txt` with
   corrected `start_s` and `end_s` values, then rerun with `--segments corrected.tsv`.
5. Verify the MP3 count and durations with `ffprobe`.
6. If the user asks for Desktop delivery, copy the finished folder there. Do not delete older
   versions unless explicitly requested.

## Quick Start

```bash
python3 path/to/cat-meow-extractor/scripts/extract_cat_meows.py \
  input.mp4 \
  --out cat_meows_complete
```

For manual corrections:

```bash
python3 path/to/cat-meow-extractor/scripts/extract_cat_meows.py \
  input.mp4 \
  --out cat_meows_complete_fixed \
  --segments corrected_segments.tsv
```

The manifest can be tab-, comma-, or space-separated. Lines may contain headers or comments;
the script uses the first two numeric fields on each data line as `start_s` and `end_s`.

## Cutting Guidance

- Use variable lengths; complete meows matter more than exact duration.
- Include a small lead-in and tail, usually 0.15-0.35 seconds.
- When two calls nearly touch, either create overlapping files or one longer file, depending on
  whether the spectrogram shows a real pause.
- Do not rely only on `silencedetect`; phone recordings often have continuous background noise.
- Use the marked spectrogram as the QA surface. Cat meows usually appear as curved or stacked
  harmonic bands in roughly 100-5000 Hz.
- Preserve the original video/audio file. Export derived files into a new folder.

## Script Notes

`scripts/extract_cat_meows.py` requires `ffmpeg`, `ffprobe`, Python 3, `numpy`, and `scipy`.
`Pillow` is optional but recommended for drawing marked spectrogram overlays.

Important options:

- `--threshold`: lower values keep weaker calls but may add false positives.
- `--pad`: extra seconds added before and after detected intervals.
- `--join-gap`: merge detections separated by short gaps.
- `--segments`: bypass auto-detection and export exact start/end intervals.
- `--normalize`: apply one-pass loudness normalization to each exported MP3.
