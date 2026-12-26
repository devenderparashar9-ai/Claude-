# Lal Gathri: 2D animated Hindi video

Code-animated 1080p explainer. Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `supertonic soundfile librosa numpy`.

1. `script.txt` edit karein
2. `python voice.py` (narration, timeline, subtitles)
3. `bash build.sh` (final video: `out/lal-gathri-1080p.mp4`)
4. `node thumb.js` (thumbnail)

Note: the ending and scene text in `scenes.js` are tied to the script; change both together.
Fonts: Baloo 2 and Kalam (SIL Open Font License).
