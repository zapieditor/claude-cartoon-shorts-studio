#!/usr/bin/env python3
"""
Procedural SFX synthesizer + -14 LUFS loudness master mixer.
Cue JSON format: [{"t": 2.4, "type": "whoosh|pop|impact|click", "amp": 0.22}, ...]
"""
import argparse
import json
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

SR = 44100


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", path,
        ]
    ).decode().strip()
    return float(out)


def add_whoosh(buf, t0, dur=0.22, amp=0.15):
    start, n = int(t0 * SR), int(dur * SR)
    lp = 0.0
    for i in range(n):
        idx = start + i
        if 0 <= idx < len(buf):
            p = i / max(1, n)
            env = math.sin(p * math.pi) ** 1.3
            alpha = 0.04 + 0.14 * math.sin(p * math.pi)
            lp += alpha * ((random.random() * 2 - 1) - lp)
            buf[idx] += lp * env * amp


def add_pop(buf, t0, amp=0.24, pitch=1.0):
    start, n = int(t0 * SR), int(0.08 * SR)
    phase = 0.0
    for i in range(n):
        idx = start + i
        if 0 <= idx < len(buf):
            t = i / SR
            f = (260.0 + 620.0 * (1.0 - math.exp(-t / 0.011))) * pitch
            phase += 2.0 * math.pi * f / SR
            env = math.sin(min(1.0, t / 0.002) * math.pi * 0.5) * math.exp(-t / 0.015)
            buf[idx] += math.sin(phase) * env * amp


def add_impact(buf, t0, amp=0.35):
    start, n = int(t0 * SR), int(0.28 * SR)
    phase = 0.0
    for i in range(n):
        idx = start + i
        if 0 <= idx < len(buf):
            t = i / SR
            f = 135.0 * math.exp(-t / 0.06) + 38.0
            phase += 2.0 * math.pi * f / SR
            env = math.exp(-t / 0.075)
            buf[idx] += (math.sin(phase) * 0.85 + (random.random() * 2 - 1) * 0.15) * env * amp


def add_click(buf, t0, amp=0.26):
    start, n = int(t0 * SR), int(0.03 * SR)
    for i in range(n):
        idx = start + i
        if 0 <= idx < len(buf):
            t = i / SR
            env = math.exp(-t / 0.003)
            s = math.sin(2 * math.pi * 2400 * t) * 0.6 + (random.random() * 2 - 1) * 0.3
            buf[idx] += s * env * amp


def main():
    p = argparse.ArgumentParser(description="Synthesize procedural SFX and master audio to -14 LUFS")
    p.add_argument("--voice", required=True, help="Voiceover audio path (MP3/WAV)")
    p.add_argument("--cues", default="", help="Optional JSON file with SFX cues")
    p.add_argument("--tail", type=float, default=0.4, help="Extra tail seconds after voice")
    p.add_argument("--out", required=True, help="Output mastered .m4a path")
    args = p.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    dur = round(probe_duration(args.voice) + args.tail, 3)
    random.seed(42)
    buf = [0.0] * int(SR * dur)

    if args.cues and os.path.isfile(args.cues):
        cues = json.load(open(args.cues, encoding="utf-8"))
        for c in cues:
            t0 = float(c.get("t", 0.0))
            kind = c.get("type", "pop")
            amp = float(c.get("amp", 0.20))
            if kind == "whoosh":
                add_whoosh(buf, t0, amp=amp)
            elif kind == "impact":
                add_impact(buf, t0, amp=amp)
            elif kind == "click":
                add_click(buf, t0, amp=amp)
            else:
                add_pop(buf, t0, amp=amp, pitch=float(c.get("pitch", 1.0)))

    peak = max((abs(x) for x in buf), default=1.0) or 1.0
    if peak > 0.92:
        scale = 0.92 / peak
        buf = [x * scale for x in buf]

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        sfx_wav = tf.name

    try:
        with wave.open(sfx_wav, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(
                struct.pack(f"<{len(buf)}h", *[int(max(-1.0, min(1.0, x)) * 32767) for x in buf])
            )

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", args.voice,
                "-i", sfx_wav,
                "-filter_complex",
                f"[0:a]aresample={SR},aformat=sample_rates={SR}:channel_layouts=mono,apad=whole_dur={dur:.3f},atrim=0:{dur:.3f}[vo];"
                f"[1:a]aresample={SR},aformat=sample_rates={SR}:channel_layouts=mono,atrim=0:{dur:.3f}[sfx];"
                f"[vo][sfx]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR},atrim=0:{dur:.3f}[out]",
                "-map", "[out]",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                args.out,
            ],
            check=True,
        )
        print(f"OK: Mastered {args.out} ({dur:.2f}s, -14 LUFS)")
    finally:
        if os.path.exists(sfx_wav):
            os.unlink(sfx_wav)


if __name__ == "__main__":
    main()
