# Cartoon presenter

An original 2D cartoon presenter for YouTube explainers on tech and AI, and a
pipeline that turns `script.txt` into an MP4 of that character talking.

## Constraints

- Windows laptop, GTX 1650 (4 GB). Free and open-source tools only, no paid APIs.
- The character must clearly be a cartoon, must not copy an existing character
  or person, and should explain topics, not give advice.
- Video is 16:9, 1920x1080.

## How we work

- One stage at a time. Show the result and wait for approval before the next.
- Commit after each approved stage. Push only when asked.
- Keep models, tool binaries and generated audio and video out of git.

## Stages

0. Setup
1. Character: three concepts, user picks, then base pose, eyes open and closed,
   and Rhubarb mouth shapes A-H and X
2. Voice: `script.txt` to WAV (Kokoro)
3. Lip sync: WAV to mouth timings (Rhubarb)
4. Render: drawings, timings and audio to MP4 (Python and FFmpeg)
