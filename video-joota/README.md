# Bittu Footwear: 2D + real clips sample (~50 sec, 1080p)

Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `voxcpm soundfile librosa numpy faster-whisper` (`torch==2.9.1`; newer torch breaks voxcpm).

1. Clips: `https://www.pexels.com/download/video/<id>/` for 9936743 (make), 31485217 (mandi), 29614664 (gali). Extract each to `clips/f/<name>/%04d.jpg` at 30 fps, 1920x1080:
   `ffmpeg -ss <start> -i <id>.mp4 -t <sec> -vf "fps=30,scale=1920:1080:flags=lanczos" -q:v 1 clips/f/<name>/%04d.jpg` (start/sec: make 0.3/4, mandi 1/5, gali 0.5/10)
2. `mkdir -p audio && python voice_gen.py`, then `python qa_voice.py`
3. `python assemble.py` (timeline, subtitles)
4. `bash build.sh` (output: `out/joota-sample-1080p.mp4`)

`refs/` holds computer-designed voices, not recordings of real people. Music and effects are synthesized in `sound.py`.
Fonts: Baloo 2 and Kalam (SIL OFL). Clips: Pexels License. Story, characters and prices are illustrative.
