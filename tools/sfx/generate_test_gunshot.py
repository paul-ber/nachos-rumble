#!/usr/bin/env python3
"""Zero-dependency procedural gunshot WAV synthesizer (Phase 0 SFX pipeline sanity test)."""

from __future__ import annotations

import argparse
import math
import random
import struct
import wave
from pathlib import Path


def synthesize_gunshot(output_path: Path, seed: int = 42, duration_sec: float = 0.45) -> tuple[float, float]:
    sample_rate = 44100
    num_samples = int(sample_rate * duration_sec)
    rng = random.Random(seed)
    samples: list[int] = []
    lowpass = 0.0

    for index in range(num_samples):
        time_sec = index / sample_rate
        transient = rng.uniform(-1.0, 1.0) * math.exp(-time_sec * 180.0) * 0.90
        freq = 42.0 + 108.0 * math.exp(-time_sec * 45.0)
        body = math.sin(2.0 * math.pi * freq * time_sec) * math.exp(-time_sec * 28.0) * 0.85
        noise = rng.uniform(-1.0, 1.0)
        lowpass = lowpass * 0.86 + noise * 0.14
        tail = lowpass * math.exp(-time_sec * 9.5) * 0.45
        mixed = max(-0.98, min(0.98, math.tanh((transient + body + tail) * 1.4)))
        samples.append(int(mixed * 32767))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(struct.pack(f"<{num_samples}h", *samples))

    peak = max(abs(sample) for sample in samples) / 32767.0
    rms = math.sqrt(sum((sample / 32767.0) ** 2 for sample in samples) / num_samples)
    return peak, rms


def main() -> int:
    parser = argparse.ArgumentParser(description="Synthesize a procedural test gunshot WAV.")
    parser.add_argument("output", type=Path, help="Output WAV path (use /tmp for throwaway tests)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    peak, rms = synthesize_gunshot(args.output, seed=args.seed)
    print(f"PASS: wrote {args.output} (44.1kHz mono 16-bit, peak={peak:.3f}, rms={rms:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
