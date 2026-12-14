#!/usr/bin/env python3
"""
Free neural voiceover + millisecond WordBoundary timings generator using edge-tts.
No API keys, no credits, zero manual recording required.
"""
import argparse
import asyncio
import json
import os
import subprocess
import edge_tts

VOICES = {
    "christopher": "en-US-ChristopherNeural",
    "andrew": "en-US-AndrewNeural",
    "guy": "en-US-GuyNeural",
    "brian": "en-US-BrianNeural",
    "jenny": "en-US-JennyNeural",
    "aria": "en-US-AriaNeural",
}


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ]
    ).decode().strip()
    return float(out)


async def generate(text: str, voice_id: str, rate: str, pitch: str, out_audio: str, out_json: str):
    os.makedirs(os.path.dirname(os.path.abspath(out_audio)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice_id,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )

    words = []
    with open(out_audio, "wb") as af:
        async for chunk in communicate.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                af.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                words.append(
                    {
                        "word": chunk["text"],
                        "start": round(start_s, 4),
                        "end": round(start_s + dur_s, 4),
                    }
                )

    duration = round(probe_duration(out_audio), 4)
    payload = {
        "voice": voice_id,
        "rate": rate,
        "pitch": pitch,
        "duration": duration,
        "word_count": len(words),
        "text": text,
        "words": words,
    }
    with open(out_json, "w", encoding="utf-8") as jf:
        json.dump(payload, jf, indent=2, ensure_ascii=False)

    print(f"OK: {out_audio} ({duration:.2f}s) | {len(words)} word boundaries -> {out_json}")


def main():
    p = argparse.ArgumentParser(description="Generate free edge-tts voiceover + WordBoundary timings.json")
    p.add_argument("--text", required=True, help="Path to script .txt file or raw text string")
    p.add_argument("--voice", default="christopher", help="Voice alias or full edge-tts voice name")
    p.add_argument("--rate", default="+6%", help="Speech rate (e.g. +0%%, +6%%, +10%%)")
    p.add_argument("--pitch", default="+0Hz", help="Voice pitch offset (e.g. +0Hz, -2Hz)")
    p.add_argument("--out-audio", required=True, help="Output MP3 path")
    p.add_argument("--out-json", required=True, help="Output timings.json path")
    args = p.parse_args()

    text = open(args.text, encoding="utf-8").read().strip() if os.path.isfile(args.text) else args.text.strip()
    voice_id = VOICES.get(args.voice.lower(), args.voice)
    asyncio.run(generate(text, voice_id, args.rate, args.pitch, args.out_audio, args.out_json))


if __name__ == "__main__":
    main()
