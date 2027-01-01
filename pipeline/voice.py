"""Turn script.txt into a WAV file with Kokoro.

    python pipeline/voice.py                       -> build/voice.wav
    python pipeline/voice.py --samples a b c       -> build/samples/<voice>.wav

To fix a pronunciation, write it inline in the script: [word](/phonemes/)
"""
import argparse
import json
import os

from art import ROOT, load_config

CONFIG = load_config()
# Must be set before Kokoro (and so huggingface_hub) is imported.
os.environ["HF_HOME"] = str(ROOT / CONFIG["paths"]["models"])
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import numpy as np
import soundfile
import torch
from kokoro import KPipeline

SAMPLE_RATE = 24000
REPO = "hexgrad/Kokoro-82M"

_pipelines = {}


def pipeline_for(voice):
    """A voice's first letter is its accent: 'a' American, 'b' British."""
    lang = voice[0]
    if lang not in _pipelines:
        shared = next(iter(_pipelines.values())).model if _pipelines else True
        _pipelines[lang] = KPipeline(lang_code=lang, repo_id=REPO, model=shared, device="cpu")
    return _pipelines[lang]


def synthesize(text, voice, speed):
    """Return (audio as float32, phonemes, words with start and end times)."""
    model = pipeline_for(voice)  # load first, so loading cannot disturb the seed
    torch.manual_seed(0)  # Kokoro adds random noise; this makes reruns identical
    results = list(model(text, voice=voice, speed=speed, split_pattern=r"\n+"))
    audio = np.concatenate([r.audio.numpy() for r in results])
    words, offset = [], 0.0
    for r in results:
        words += [{"word": t.text, "start": round(offset + t.start_ts, 3), "end": round(offset + t.end_ts, 3)}
                  for t in r.tokens if t.start_ts is not None and t.end_ts is not None]
        offset += len(r.audio) / SAMPLE_RATE
    return audio, " ".join(r.phonemes for r in results), words


def save(path, audio):
    path.parent.mkdir(parents=True, exist_ok=True)
    soundfile.write(path, audio, SAMPLE_RATE, subtype="PCM_16")
    peak = float(np.abs(audio).max())
    rms = float(np.sqrt(np.mean(audio**2)))
    print(f"{path.relative_to(ROOT)}  {len(audio) / SAMPLE_RATE:.1f} s  "
          f"peak {20 * np.log10(peak):.1f} dBFS  average {20 * np.log10(rms):.1f} dBFS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", nargs="+", metavar="VOICE")
    args = parser.parse_args()

    settings = CONFIG["voice"]
    build = ROOT / CONFIG["paths"]["build"]
    text = (ROOT / "script.txt").read_text(encoding="utf-8").strip()

    jobs = ([(v, build / "samples" / f"{v}.wav") for v in args.samples] if args.samples
            else [(settings["name"], build / "voice.wav")])
    for voice, path in jobs:
        audio, phonemes, words = synthesize(text, voice, settings["speed"])
        save(path, audio)
        if not args.samples:  # the render uses these to time expression changes
            (build / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
        print(f"  {phonemes}")


if __name__ == "__main__":
    main()
