# चार लिफ़ाफ़े (sample, ~70 sec, 16:9, 1080p)

2D cartoon story: ₹10,000 split into four envelopes. Story, characters and amounts are illustrative.

Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `torch==2.9.1 voxcpm soundfile librosa numpy faster-whisper`.

1. Clip: Pexels 31485217 → `ffmpeg -ss 7 -i m.mp4 -t 6 -vf "fps=30,scale=1920:1080:flags=lanczos" -q:v 1 clips/f/mandi/%04d.jpg`
2. `mkdir -p audio && python voice_gen.py`, check with `python qa_voice.py`; redo lines with `python voice_gen.py 3,9 40` and `python pick.py 3,9 keep`
3. `python assemble.py`, then `bash build.sh` (output in `out/`)

`refs/` holds computer-designed voices. Music and effects are synthesized in `sound.py`. Fonts: Baloo 2 and Kalam (SIL OFL).

## 3D version

`bash build3d.sh` renders the same story with 3D characters and sets (output `out/char-lifafe-3d-1080p.mp4`). It also needs `three`, `esbuild` and `playwright` (Chromium) on `NODE_PATH`. Models are in `chars3d.js`, sets and props in `web3d.js`. `node render3d.js still <dir> 6.6,20` writes single frames for a quick check.

## Realistic sample

`real/` turns one still of the hero into moving shots (depth layers, breathing, small head and hand movement) and cuts them with stock footage.

1. `python real/depth.py image.png depth.npy`
2. `node real/text.js <out>`
3. With `IMG`, `DEP`, `OUT` and `ST` (stock folder) set: `python real/make.py part 0 1 2 3 4 5 6`, then `python real/make.py audio`
4. Join `s0.mp4` to `s6.mp4` and mux `mix.wav` as in `build3d.sh`

Stock (Pexels): 15534764, 29625844, 31485217. The hero image is not kept in the repository.

## Final-style 3D sample

`final/` holds a 27 s sample with a livelier hero: he walks, gestures and talks to the camera. From `final/`, make the voices into `audio/`, run `python ../assemble.py`, then from here `DIR=final NAME=char-lifafe-3d-final-sample bash build3d.sh`.

## Full 3D video

`full/` is the complete story (98 lines, every line has its own shot in `full/scenes.js`). From `full/`: `python voice.py 107`, `python ../pick.py 0,1,...`, `python ../assemble.py`. Then from here `DIR=full NAME=char-lifafe-3d-full bash build3d.sh`.
