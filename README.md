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

| Command | Result |
|---|---|
| `.\.venv\Scripts\python.exe pipeline\preview.py` | Character review sheets in `build/` |
| `.\.venv\Scripts\python.exe pipeline\voice.py` | `script.txt` spoken, in `build/voice.wav` |
| `.\.venv\Scripts\python.exe pipeline\lipsync.py --preview` | Mouth timings in `build/mouth.json`, plus a rough preview video |

The voice and speed are set in `config.toml`.

## Status

Setup, character (Nodi, see `character/concept.md`), voice and lip sync are done.
The render is not finished yet.
