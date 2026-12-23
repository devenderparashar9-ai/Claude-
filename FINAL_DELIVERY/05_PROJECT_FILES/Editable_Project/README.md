# Editable project

This is a scripted project, not a Premiere, DaVinci or CapCut file. The edit is a text list, so a change means editing one line and rendering again.

## Quick changes in a normal editor

| To do this | Use |
|---|---|
| Replace the narration with your own voice | `audio/music_effects_stem.flac` (music and effects without the voice). It is already mixed to dip where the current narration speaks, so keep a similar pace. |
| Replace one line of narration | `narration_takes/001.flac` to `071.flac`, numbered in script order |
| Reuse a graphic | `04_GRAPHICS/Financial_Graphics`, as MP4 and PNG |
| Edit the subtitles | `03_SUBTITLES/Hindi_Subtitles.srt`. The final video also has subtitles burned in. |

## Files

| File | Purpose |
|---|---|
| `script.txt` | Script, with the spoken form of every number |
| `story.py` | The edit: which shot starts on which word, and on-screen text |
| `gfx/index.html` | All motion graphics |
| `plan.py` | Turns the script, voice timing and `story.py` into a timeline |
| `voice.py`, `music.py`, `mix.py` | Narration mastering, original music, final mix |
| `shot.py`, `gfx.js`, `join.py`, `final.sh` | Rendering |
| `ass.py` | Subtitles and on-screen text |

## Rebuild

Needs Python 3, ffmpeg, Node with Playwright, the Mukta font, and the Python packages numpy, scipy, soundfile, librosa, pandas, pyarrow and faster-whisper. Making new narration also needs VoxCPM2.

The scripts expect this layout: clips in `../clips/<ID>.mp4`, narration in `trim/NNN.wav` and word timings in `align/NNN.json`. Convert the files in `narration_takes` to WAV for `trim`. Copy the per-segment `A` entries from `plan.json` for `align`, or run `align.py` on your own takes placed in `raw`.

1. Download the clips listed in `Media_Attribution.md`.
2. Run `music.py`, `plan.py`, `ass.py` and `gfxlist.py`.
3. Run `shot.py`, then `node gfx.js 0 1`, then `join.py`.
4. Run `voice.py`, `mix.py` and `final.sh`.
