# Cartoon presenter

Turns a script into an MP4 of an original cartoon character explaining a topic.
Runs locally on Windows with free and open-source tools.

## Setup

1. Install Python 3.12 (`winget install --id Python.Python.3.12`) and FFmpeg
   (on `PATH`).
2. Create the environment and install the packages:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Download the Windows zip of
   [Rhubarb Lip Sync 1.14.0](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0)
   and unpack it so that `tools/rhubarb/rhubarb.exe` exists.

The Kokoro model downloads into `models/` on first use.

## Use

Make the video from `script.txt`:

```powershell
.\.venv\Scripts\python.exe make_video.py
```

The result is `build/video.mp4` (1920x1080, H.264 and AAC).

To run one step, or to review the artwork:

| Command (with `.\.venv\Scripts\python.exe`) | Result |
|---|---|
| `pipeline\preview.py` | Character review sheets in `build/` |
| `pipeline\voice.py` | `build/voice.wav` and word timings |
| `pipeline\lipsync.py --preview` | Mouth timings, plus a rough close-up video |
| `pipeline\render.py` | `build/video.mp4` from the two steps above |

`config.toml` sets the voice and speed, the words where Nodi changes expression,
and the loudness. The character is Nodi; see `character/concept.md`.
