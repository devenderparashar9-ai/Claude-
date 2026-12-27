# चार लिफ़ाफ़े (sample, ~70 sec, 16:9, 1080p)

2D cartoon story: ₹10,000 split into four envelopes. Story, characters and amounts are illustrative.

Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `torch==2.9.1 voxcpm soundfile librosa numpy faster-whisper`.

1. Clip: Pexels 31485217 → `ffmpeg -ss 7 -i m.mp4 -t 6 -vf "fps=30,scale=1920:1080:flags=lanczos" -q:v 1 clips/f/mandi/%04d.jpg`
2. `mkdir -p audio && python voice_gen.py`, check with `python qa_voice.py`; redo lines with `python voice_gen.py 3,9 40` and `python pick.py 3,9 keep`
3. `python assemble.py`, then `bash build.sh` (output in `out/`)

`refs/` holds computer-designed voices. Music and effects are synthesized in `sound.py`. Fonts: Baloo 2 and Kalam (SIL OFL).
