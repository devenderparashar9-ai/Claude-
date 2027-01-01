# ₹5,000 में 60 किलो: Panipat की बंद भेल

Project files for a 7-8 minute Hindi explainer, 1920x1080. Footage, renders and the final MP4 are not in git.

Build order (from this folder, clips in `clips/`):
`tts.py` → `cut.py` → `align.py` → `plan.py` → `voice.py` → `gfxlist.py` → `node gfx.js 0 1` and `shot.py` → `mix.py` → `ass.py` → `docs.py` → `join.py` → `bash final.sh final.mp4`

- `script.txt`: narration, `{shown|spoken}`
- `story.py`: which shot goes on which words
- `b3/`: Blender scenes for the bales, the two tests and the close-ups (`b3/all.sh`)
- `upload_base.txt`: title, description, sources, credits, tags

Visuals are stock footage and 3D, not real Panipat shops. Raju and his numbers are an example.
