"""Transcribe spoken playtest feedback recordings (local, offline after the first model download).

Needs: ffmpeg on PATH, and `pip install faster-whisper numpy`.

Usage: py -3 -I transcribe_feedback.py <wav file or folder> [model]
Writes <name>.txt next to each .wav that has no .txt yet. Default model: small.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def load_audio(path: Path) -> np.ndarray:
    """Decode to 16 kHz mono float32 with ffmpeg (avoids the PyAV version clash)."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("ffmpeg not found on PATH")
    raw = subprocess.run(
        [ffmpeg, "-nostdin", "-v", "error", "-i", str(path), "-f", "s16le",
         "-ac", "1", "-ar", "16000", "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    target = Path(sys.argv[1])
    model_name = sys.argv[2] if len(sys.argv) > 2 else "small"
    wavs = [target] if target.is_file() else sorted(target.glob("*.wav"))
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    for wav in wavs:
        out = wav.with_suffix(".txt")
        if out.exists():
            print(f"skip (exists): {out.name}")
            continue
        segments, info = model.transcribe(load_audio(wav), language="en", vad_filter=True)
        text = " ".join(s.text.strip() for s in segments).strip()
        out.write_text(text + "\n", encoding="utf-8")
        print(f"{wav.name}: {info.duration:.1f}s -> {out.name}")
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
