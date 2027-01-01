"""Turn build/voice.wav into mouth timings with Rhubarb Lip Sync.

    python pipeline/lipsync.py              -> build/mouth.json
    python pipeline/lipsync.py --preview    also build/lipsync_preview.mp4
"""
import argparse
import bisect
import json
import math
import re
import subprocess
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

from art import MOUTHS, ROOT, compose, load_config

CONFIG = load_config()
BUILD = ROOT / CONFIG["paths"]["build"]
WAV, CUES = BUILD / "voice.wav", BUILD / "mouth.json"


def dialog_file():
    """script.txt, minus any [word](/phonemes/) pronunciation markup."""
    script = ROOT / "script.txt"
    text = script.read_text(encoding="utf-8")
    plain = re.sub(r"\[([^\]]+)\]\(/[^)]*/\)", r"\1", text)
    if plain == text:
        return script
    copy = BUILD / "dialog.txt"
    copy.write_text(plain, encoding="utf-8")
    return copy


def run_rhubarb():
    subprocess.run(
        [str(ROOT / CONFIG["tools"]["rhubarb"]), "--quiet",
         "--recognizer", "pocketSphinx", "--extendedShapes", "GHX",
         "--threads", "1",  # more threads make the timings vary between runs
         "--dialogFile", str(dialog_file()), "--exportFormat", "json",
         "--output", str(CUES), str(WAV)],
        check=True,
    )


def load_cues():
    """Return (cues, duration), checking the cues cover the audio without gaps."""
    data = json.loads(CUES.read_text(encoding="utf-8"))
    cues, duration = data["mouthCues"], data["metadata"]["duration"]
    assert cues[0]["start"] == 0 and abs(cues[-1]["end"] - duration) < 0.02, "cues do not cover the audio"
    assert all(a["end"] == b["start"] for a, b in zip(cues, cues[1:])), "gap or overlap in cues"
    assert {c["value"] for c in cues} <= set(MOUTHS), "unknown mouth shape"
    return cues, duration


def mouth_track(cues, duration, fps):
    """The mouth shape for each video frame, sampled at the middle of the frame."""
    starts = [c["start"] for c in cues]
    return [cues[bisect.bisect_right(starts, (i + 0.5) / fps) - 1]["value"]
            for i in range(math.ceil(duration * fps))]


def preview(cues, duration):
    """A rough close-up with the current shape letter, for judging the sync."""
    fps = CONFIG["video"]["fps"]
    background = CONFIG["video"]["background"]
    size, face = (960, 540), (620, 150, 1300, 690)
    big = ImageFont.truetype("arialbd.ttf", 140)
    small = ImageFont.truetype("arial.ttf", 30)

    base = {}
    for shape in MOUTHS:
        frame = Image.new("RGB", size, background)
        frame.paste(compose(background, mouth=shape).crop(face).convert("RGB"), (0, 0))
        ImageDraw.Draw(frame).text((820, 240), shape, font=big, fill="#26213a", anchor="mm")
        base[shape] = frame

    out = BUILD / "lipsync_preview.mp4"
    ffmpeg = subprocess.Popen(
        [CONFIG["tools"]["ffmpeg"], "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-",
         "-i", str(WAV), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE,
    )
    for i, shape in enumerate(mouth_track(cues, duration, fps)):
        frame = base[shape].copy()
        ImageDraw.Draw(frame).text((820, 360), f"{i / fps:.1f} s", font=small, fill="#26213a", anchor="mm")
        ffmpeg.stdin.write(frame.tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg failed")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()

    run_rhubarb()
    cues, duration = load_cues()
    counts = Counter(c["value"] for c in cues)
    short = sum(c["end"] - c["start"] < 1 / CONFIG["video"]["fps"] for c in cues)
    print(f"{len(cues)} cues over {duration:.2f} s, {short} shorter than one frame")
    print("  ".join(f"{s}:{counts[s]}" for s in MOUTHS))
    if args.preview:
        print(preview(cues, duration))


if __name__ == "__main__":
    main()
