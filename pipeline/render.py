"""Render the drawings, mouth timings and voice to build/video.mp4."""
import json
import math
import random
import re
import subprocess

from art import ROOT, compose, load_config
from lipsync import BUILD, WAV, load_cues, mouth_track

CONFIG = load_config()
FFMPEG = CONFIG["tools"]["ffmpeg"]
MASTER, VIDEO = BUILD / "voice_master.wav", BUILD / "video.mp4"

BLINK_EVERY = (2.5, 5.0)   # seconds between blinks
BLINK_FRAMES = 3


def normalise(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def expression_track(frames, fps):
    """The expression for each frame, from the phrases listed in config.toml."""
    words = json.loads((BUILD / "words.json").read_text(encoding="utf-8"))
    spoken = [(normalise(w["word"]), w["start"]) for w in words if normalise(w["word"])]
    changes = []
    for cue in CONFIG.get("expressions", []):
        wanted = [normalise(w) for w in cue["at"].split()]
        for i in range(len(spoken) - len(wanted) + 1):
            if [w for w, _ in spoken[i:i + len(wanted)]] == wanted:
                changes.append((spoken[i][1], cue["expression"]))
                break
        else:
            raise SystemExit(f"config.toml: {cue['at']!r} is not in the script")
    changes.sort()

    track = ["neutral"] * frames
    for start, expression in changes:
        first = round(start * fps)
        track[first:] = [expression] * (frames - first)
        print(f"{start:6.2f} s  {expression}")
    return track


def eye_track(expressions, fps):
    """Open, with a short blink every few seconds. The same on every run."""
    rng = random.Random(1)
    frames = len(expressions)
    track = ["open"] * frames
    i = round(rng.uniform(*BLINK_EVERY) * fps)
    while i + BLINK_FRAMES < frames:
        # Do not blink over a change of expression, or it goes unseen.
        nearby = expressions[max(0, i - fps // 2):i + fps // 2]
        if len(set(nearby)) == 1:
            track[i:i + BLINK_FRAMES] = ["closed"] * BLINK_FRAMES
            i += round(rng.uniform(*BLINK_EVERY) * fps)
        else:
            i += fps // 2
    return track


def measure(path):
    """Return (integrated loudness in LUFS, true peak in dBFS)."""
    log = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path),
                          "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    summary = log[log.rindex("Summary:"):]
    return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary)[1]),
            float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)[1]))


# Evens out the louder syllables first, so the limiter has less to do.
COMPRESSOR = "acompressor=threshold=0.05:ratio=3:attack=5:release=100:knee=4"


def master_audio():
    """Boost to the target loudness, with a limiter holding the peaks down."""
    target = CONFIG["audio"]["loudness_lufs"]
    # Limit below the ceiling, because AAC encoding can raise peaks a little.
    limit = 10 ** ((CONFIG["audio"]["true_peak_db"] - 0.7) / 20)
    gain = target - measure(WAV)[0]
    for _ in range(5):
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(WAV), "-af",
                        f"{COMPRESSOR},aresample=192000,volume={gain:.2f}dB,"
                        f"alimiter=limit={limit:.4f}:attack=5:release=60:level=false,aresample=48000",
                        "-c:a", "pcm_s16le", str(MASTER)], check=True)
        error = target - measure(MASTER)[0]
        if abs(error) <= 0.2:
            break
        gain += error  # limiting removes some loudness, so push a bit harder
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(WAV), "-af", COMPRESSOR,
                    str(BUILD / "voice_compressed.wav")], check=True)
    trimmed = measure(BUILD / "voice_compressed.wav")[1] + gain - 20 * math.log10(limit)
    print(f"voice boosted by {gain:.1f} dB; limiter takes up to {trimmed:.1f} dB off the peaks")


def main():
    video = CONFIG["video"]
    width, height, fps = video["width"], video["height"], video["fps"]
    cues, duration = load_cues()
    mouths = mouth_track(cues, duration, fps)
    expressions = expression_track(len(mouths), fps)
    eyes = eye_track(expressions, fps)
    master_audio()

    ffmpeg = subprocess.Popen(
        [FFMPEG, "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
         "-i", str(MASTER),
         "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "18",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(VIDEO)],
        stdin=subprocess.PIPE,
    )
    drawn = {}  # each distinct picture is composed only once
    for state in zip(mouths, eyes, expressions):
        if state not in drawn:
            mouth, eye, expression = state
            frame = compose(video["background"], mouth=mouth, eyes=eye, expression=expression)
            drawn[state] = frame.convert("RGB").resize((width, height)).tobytes()
        ffmpeg.stdin.write(drawn[state])
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg failed")

    loudness, peak = measure(VIDEO)
    print(f"{VIDEO.relative_to(ROOT)}  {len(mouths) / fps:.2f} s  {len(drawn)} distinct pictures  "
          f"{loudness:.1f} LUFS  true peak {peak:.1f} dBFS")


if __name__ == "__main__":
    main()
