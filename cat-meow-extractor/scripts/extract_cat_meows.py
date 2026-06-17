#!/usr/bin/env python3
"""Extract likely complete cat meows from a media file into MP3 clips."""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required command: {name}")


def media_duration(path: Path) -> float:
    result = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ]
    )
    return float(result.stdout.strip())


def extract_wav(source: Path, wav_path: Path, sample_rate: int) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(source),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(sample_rate),
            str(wav_path),
        ],
        check=True,
    )


def read_audio(wav_path: Path) -> tuple[int, np.ndarray]:
    sr, audio = wavfile.read(wav_path)
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    audio = audio.astype(np.float32)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak:
        audio /= peak
    return sr, audio


def robust_z(values: np.ndarray) -> np.ndarray:
    med = np.median(values)
    mad = np.median(np.abs(values - med)) + 1e-9
    return (values - med) / (1.4826 * mad)


def detect_segments(
    audio: np.ndarray,
    sr: int,
    threshold: float,
    pad: float,
    join_gap: float,
    min_duration: float,
    low_hz: float,
    high_hz: float,
) -> list[tuple[float, float, float]]:
    nperseg = 2048
    noverlap = 1536
    freqs, times, stft = signal.stft(
        audio,
        fs=sr,
        window="hann",
        nperseg=nperseg,
        noverlap=noverlap,
        boundary=None,
        padded=False,
    )
    if len(times) < 2:
        return []

    mag = np.abs(stft)
    band = (freqs >= low_hz) & (freqs <= high_hz)
    if not np.any(band):
        return []

    band_mag = mag[band]
    band_freqs = freqs[band]
    log_mag = 20 * np.log10(band_mag + 1e-6)

    hop = float(times[1] - times[0])
    bg_window = max(3, int(round(2.0 / hop)))
    if bg_window % 2 == 0:
        bg_window += 1

    background = ndimage.median_filter(log_mag, size=(1, bg_window), mode="nearest")
    residual = np.maximum(log_mag - background, 0)

    weights = 1 / np.sqrt(np.maximum(band_freqs, 1) / 600)
    weights = np.clip(weights, 0.35, 1.8)
    score = (residual * weights[:, None]).mean(axis=0)

    energy = np.log10((band_mag**2).sum(axis=0) + 1e-12)
    lo, hi = np.percentile(energy, [10, 95])
    energy_norm = (energy - lo) / (hi - lo + 1e-9)
    score *= 0.5 + 0.8 * np.clip(energy_norm, 0, 1)

    smooth_window = max(1, int(round(0.10 / hop)))
    score = np.convolve(score, np.ones(smooth_window) / smooth_window, mode="same")
    z = robust_z(score)

    active = np.where(z > threshold)[0]
    if active.size == 0:
        return []

    join_frames = max(1, int(round(join_gap / hop)))
    intervals: list[tuple[int, int]] = []
    start = active[0]
    prev = active[0]
    for frame in active[1:]:
        if frame - prev <= join_frames:
            prev = frame
        else:
            intervals.append((start, prev))
            start = prev = frame
    intervals.append((start, prev))

    duration = len(audio) / sr
    segments: list[tuple[float, float, float]] = []
    for start_frame, end_frame in intervals:
        start_s = max(0.0, float(times[start_frame]) - pad)
        end_s = min(duration, float(times[end_frame]) + pad)
        if end_s - start_s < min_duration:
            continue
        peak_frame = start_frame + int(np.argmax(z[start_frame : end_frame + 1]))
        segments.append((start_s, end_s, float(times[peak_frame])))

    return merge_segments(segments, max_gap=0.08)


def merge_segments(
    segments: list[tuple[float, float, float]], max_gap: float
) -> list[tuple[float, float, float]]:
    merged: list[list[float]] = []
    for start, end, center in sorted(segments):
        if not merged or start - merged[-1][1] > max_gap:
            merged.append([start, end, center])
        else:
            merged[-1][1] = max(merged[-1][1], end)
            if start <= center <= end:
                merged[-1][2] = center
    return [(start, end, center) for start, end, center in merged]


def parse_segments(path: Path, duration: float) -> list[tuple[float, float, float]]:
    segments: list[tuple[float, float, float]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        normalized = line.replace(",", " ").replace("\t", " ")
        nums: list[float] = []
        for part in normalized.split():
            try:
                nums.append(float(part))
            except ValueError:
                continue
        if len(nums) < 2:
            continue
        if len(nums) >= 3 and float(nums[0]).is_integer() and nums[1] < nums[2]:
            start, end = nums[1], nums[2]
        else:
            start, end = nums[0], nums[1]
        start = max(0.0, min(start, duration))
        end = max(0.0, min(end, duration))
        if end <= start:
            continue
        center = start + (end - start) / 2
        segments.append((start, end, center))
    return segments


def export_mp3(
    source: Path,
    out_path: Path,
    start: float,
    end: float,
    bitrate: str,
    normalize: bool,
) -> None:
    length = max(0.01, end - start)
    fade_out = max(0.0, length - 0.04)
    filters = [
        "afade=t=in:st=0:d=0.02",
        f"afade=t=out:st={fade_out:.3f}:d=0.04",
    ]
    if normalize:
        filters.append("loudnorm=I=-18:TP=-1.5:LRA=11")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{start:.3f}",
            "-t",
            f"{length:.3f}",
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-vn",
            "-ac",
            "1",
            "-ar",
            "44100",
            "-af",
            ",".join(filters),
            "-b:a",
            bitrate,
            str(out_path),
        ],
        check=True,
    )


def write_manifest(out_dir: Path, rows: list[tuple[int, float, float, float, str]]) -> None:
    text = "index\tstart_s\tend_s\tduration_s\tfile\n"
    for index, start, end, length, name in rows:
        text += f"{index:02d}\t{start:.3f}\t{end:.3f}\t{length:.3f}\t{name}\n"
    (out_dir / "segments.txt").write_text(text, encoding="utf-8")


def create_spectrogram(source: Path, out_dir: Path, duration: float, segments: list[tuple[float, float, float]]) -> None:
    raw_path = out_dir / "spectrogram.png"
    marked_path = out_dir / "spectrogram_marked.png"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(source),
            "-lavfi",
            "showspectrumpic=s=2400x900:legend=disabled:scale=log",
            "-frames:v",
            "1",
            str(raw_path),
        ],
        check=True,
    )
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return

    image = Image.open(raw_path).convert("RGB")
    draw = ImageDraw.Draw(image)
    width, height = image.size
    for index, (start, end, center) in enumerate(segments, 1):
        x1 = int(round(start / duration * (width - 1)))
        x2 = int(round(end / duration * (width - 1)))
        xc = int(round(center / duration * (width - 1)))
        color = (0, 255, 90)
        draw.rectangle([(x1, 0), (x2, height - 1)], outline=color, width=2)
        draw.line([(xc, 0), (xc, height - 1)], fill=(0, 220, 255), width=1)
        draw.rectangle([(x1 + 2, 2), (x1 + 42, 20)], fill=(0, 0, 0))
        draw.text((x1 + 4, 4), str(index), fill=(255, 255, 255))
    image.save(marked_path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Video or audio file to process.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    parser.add_argument("--segments", type=Path, help="Optional manifest with start/end seconds.")
    parser.add_argument("--threshold", type=float, default=0.9, help="Detection threshold; lower keeps weaker calls.")
    parser.add_argument("--pad", type=float, default=0.25, help="Seconds of padding on both sides.")
    parser.add_argument("--join-gap", type=float, default=0.35, help="Merge detections separated by this gap.")
    parser.add_argument("--min-duration", type=float, default=0.35, help="Drop shorter detected intervals.")
    parser.add_argument("--low-hz", type=float, default=100.0, help="Low frequency bound for detection.")
    parser.add_argument("--high-hz", type=float, default=5000.0, help="High frequency bound for detection.")
    parser.add_argument("--bitrate", default="192k", help="MP3 bitrate.")
    parser.add_argument("--sample-rate", type=int, default=44100, help="Temporary analysis sample rate.")
    parser.add_argument("--normalize", action="store_true", help="Apply one-pass loudness normalization.")
    parser.add_argument("--no-spectrogram", action="store_true", help="Skip spectrogram image generation.")
    args = parser.parse_args()

    source = args.input.expanduser().resolve()
    if not source.exists():
        raise SystemExit(f"Input not found: {source}")

    require_tool("ffmpeg")
    require_tool("ffprobe")
    duration = media_duration(source)

    out_dir = args.out.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.segments:
        segments = parse_segments(args.segments.expanduser().resolve(), duration)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "audio.wav"
            extract_wav(source, wav_path, args.sample_rate)
            sr, audio = read_audio(wav_path)
            segments = detect_segments(
                audio,
                sr,
                threshold=args.threshold,
                pad=args.pad,
                join_gap=args.join_gap,
                min_duration=args.min_duration,
                low_hz=args.low_hz,
                high_hz=args.high_hz,
            )

    if not segments:
        raise SystemExit("No segments found. Try lowering --threshold or provide --segments.")

    rows: list[tuple[int, float, float, float, str]] = []
    digits = max(2, int(math.log10(len(segments))) + 1)
    for index, (start, end, _center) in enumerate(segments, 1):
        name = f"cat_meow_{index:0{digits}d}_{start:06.2f}-{end:06.2f}s.mp3"
        out_path = out_dir / name
        export_mp3(source, out_path, start, end, args.bitrate, args.normalize)
        rows.append((index, start, end, end - start, name))

    write_manifest(out_dir, rows)
    if not args.no_spectrogram:
        create_spectrogram(source, out_dir, duration, segments)

    print(f"Wrote {len(rows)} MP3 files to {out_dir}")
    print(f"Manifest: {out_dir / 'segments.txt'}")
    if not args.no_spectrogram:
        print(f"Marked spectrogram: {out_dir / 'spectrogram_marked.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
