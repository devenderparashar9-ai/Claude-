# Panipat Wholesale Market (Noida) – factory tour edit

9:16, 1080x1920, 30 fps. The rendered MP4 is not in git (size); everything needed to rebuild it is.

| File | What it is |
|---|---|
| `timeline.py` | The edit: every cut, B-roll cover, transition (times = original vlog clock) |
| `engine.py`, `render_shots.py` | Shot renderer: colour, push-in, whip/zoom cuts |
| `captions.py` | Hindi captions, price cards, titles. `CONTACT = ''` puts a phone number at the top of the frame |
| `mix.py` | Voice clean-up, ducked music, SFX, loom ambience |
| `subtitles_hi.srt` | Hindi subtitles for YouTube |

## Rebuild
1. HLG clips (2449, 2452, 2454) to SDR: `scale=3414:1920,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
2. `python3 render_shots.py <uploads> <sdr_clips> <segments> [shot numbers]`, then concat `<segments>/list.txt` to `base.mp4`
3. `python3 mix.py <audio_dir> <music_dir> voice.wav mix.wav`
4. `python3 captions.py cap.ass subtitles_hi.srt`
5. `ffmpeg -i base.mp4 -i mix.wav -vf ass=cap.ass:fontsdir=fonts -c:v libx264 -preset faster -crf 17 -c:a aac -b:a 256k final.mp4`

Needs: ffmpeg, numpy, opencv-python-headless, the RNNoise model `rn.rnnn`, fonts Mukta + Anton (OFL).
Music: "Motivating Mornings" (Mixkit #33). SFX: Mixkit 1489, 1490, 1492, 2903. Mixkit free licence.
