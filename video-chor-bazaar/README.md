# चोर बाज़ार का असली हिसाब (16:9 Hindi video)

Order of work: `tts.py` (narration) → `align.py` (word times) → `plan.py` (timeline from `story.py`) → `gfxlist.py`, `shot.py`, `gfx.js` (shots) → `join.py` → `music.py`, `voice.py`, `mix.py` (sound) → `ass.py`, `docs.py` (captions, upload text) → `final.sh`.

- `script.txt` narration, `story.py` shot list with Pexels clip ids, `gfx/index.html` motion graphics.
- `download_clip.sh` fetches a clip by id; put clips in `clips/` or set `CLIPS`. Set `VOX` to a local VoxCPM2 folder.
- `audio/m_hook.wav` is "Mystery Bazaar" and `audio/m_end.wav` is "Dhaka", both by Kevin MacLeod (incompetech.com, CC BY 4.0). Convert them to 48 kHz WAV.
- Upload text and sources are in `upload.txt`. Rendered media is not stored here.
