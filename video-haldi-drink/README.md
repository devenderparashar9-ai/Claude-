# Haldi morning drink reel

Edit project for the 77 s, 1080x1920, 30 FPS reel. The rendered MP4 (113 MB) is over GitHub's 100 MB limit, so it is not in git.

- `tl.py`: timeline (voice pieces, shots, captions, steps)
- `rn.py`: picture render (grade, zooms, captions, callouts, CTA)
- `au.py`: audio mix (voice, sound effects, ducked music)
- `jobs`, `list`: frame ranges and concat order

Needed in the same folder: `A.mp4`, `B.mp4`, `C.mp4` (source clips in recording order), `an/{A,B,C}48.wav` (48 kHz mono audio), `dfn/out/{A,B,C}48.wav` (the same, after DeepFilterNet `-a 24`), `fonts/Mukta-ExtraBold.ttf`, `fonts/Mukta-Bold.ttf`, `mus/bechillin.mp3` ("Be Chillin", FreePD, public domain).

    python3 au.py
    xargs -P4 -L1 python3 rn.py < jobs
    ffmpeg -f concat -safe 0 -i list -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest final.mp4
