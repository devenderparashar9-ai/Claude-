# Jooton ka dhandha: 2D + real clips video (~8.5 min, 1080p)

Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `voxcpm soundfile librosa numpy faster-whisper` (`torch==2.9.1`; newer torch breaks voxcpm).

1. Clips: `https://www.pexels.com/download/video/<id>/`, each extracted to `clips/f/<name>/%04d.jpg`:
   `ffmpeg -ss <start> -i <id>.mp4 -t <sec> -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080" -q:v 1 clips/f/<name>/%04d.jpg`

   | name | id | start / sec |
   |---|---|---|
   | make | 9936743 | 0.3 / 4 |
   | mandi | 31485217 | 1 / 5 |
   | mandi2 | 31485217 | 6 / 9 |
   | gali | 29614664 | 0.5 / 10 |
   | plat | 35333121 | 0 / 9 |
   | train | 29639910 | 0 / 9 |
   | cash | 15534764 | 0 / 7.9 |
   | mach | 31593748 | 1 / 8.5 |
   | cut | 4455884 | 0 / 6 |
   | stitch | 4456103 | 1 / 9 |
   | craft | 34799299 | 5 / 9 |
   | sole | 40318141 | 0 / 11 |
   | paint | 40318152 | 0 / 9 |
   | godown | 37208839 | 0 / 8.5 |
   | sadak | 35183812 | 0 / 12 |

2. `mkdir -p audio && python voice_gen.py`, then `python qa_voice.py`. Redo weak lines with `python voice_gen.py 5,17 40` and `python pick.py 5,17 keep`.
3. `python assemble.py` (timeline, subtitles), `python finish_text.py` (chapters, upload text)
4. `bash build.sh` (output: `out/jooton-ka-dhandha-1080p.mp4`), `node thumb.js` (thumbnail)

`node render.js still <dir> lines` writes one frame per script line for a quick visual check.

`refs/` holds computer-designed voices, not recordings of real people. Music and effects are synthesized in `sound.py`.
Fonts: Baloo 2 and Kalam (SIL OFL). Clips: Pexels License. Story, characters and prices are illustrative.
