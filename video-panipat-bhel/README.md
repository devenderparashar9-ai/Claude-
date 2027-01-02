# ₹5,000 में 60 किलो: Panipat की बंद भेल

Project files for a 7-8 minute Hindi explainer, 1920x1080. Footage, renders and the final MP4 are not in git.

Build order (from this folder, clips in `clips/`):
`tts.py` → `cut.py` → `align.py` → `pace.py` → `plan.py` → `voice.py` → `gfxlist.py` → `node gfx.js 0 1` and `shot.py` → `mix.py` → `ass.py` → `docs.py` → `join.py` → `bash final.sh final.mp4`

- `script.txt`: narration, `{shown|spoken}`
- `story.py`: which shot goes on which words
- `b3/`: Blender scenes for the bales, the two tests and the close-ups (`b3/all.sh`)
- `khuli_fix.py`: after `b3/all.sh`, puts real frames into the fast part of the opening shot (render them with `khuli.py -- 40 42 ... 90`)
- `thumb.html`, `thumb.js`: thumbnail
- `upload_base.txt`, `upload.txt`: title, description, sources, credits, tags; `subtitles.srt`: captions

Visuals are stock footage and 3D, not real Panipat shops. Raju and his numbers are an example.

## Reel (9:16, 48 s)

`reel/` holds the short vertical version: `script.txt` (narration), `tts.py` (voice groups), `reel.py` (shots, captions, sound, final encode), `khuli_v.py` (opening-bale clip), `cover.ass`, `caption.txt`. The 3D scenes are rendered again in portrait with `VERT=1` (`b3/reel.sh`). It uses `cut.py`, `align.py`, `pace.py` and `parse2.py` from this folder. Rendered video, stock clips and music are not in git.
