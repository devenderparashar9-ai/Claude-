# Do bhai, do dukaan: 2D animated Hindi video

Code-animated 1080p story about the cement and steel trade. Needs Node with `@napi-rs/canvas`, ffmpeg, and Python with `voxcpm soundfile librosa numpy faster-whisper`.

1. `script.txt` edit karein (scenes line number se jude hain: line badhe/ghate to `scenes.js` ka `V[n]` bhi badlein)
2. `python voice_gen.py` (har line bhaav ke saath, CPU par dheema), phir `python qa_voice.py`
3. `python assemble.py` (timeline, subtitles)
4. `bash build.sh` (final video: `out/do-dukaan-1080p.mp4`)
5. `node thumb.js` (thumbnail)

`refs/` holds computer-designed voices, not recordings of real people.
Fonts: Baloo 2 and Kalam (SIL Open Font License).
