# उतरी हुई शर्ट का आखिरी सफ़र

6.5 मिनट की हिंदी डॉक्यूमेंट्री-स्टाइल वीडियो: एक पुरानी शर्ट, दान के डिब्बे से पानीपत और फिर कंबल तक। असली स्टॉक फुटेज + 3D सीन (Blender Cycles)।

- `script.txt` बोली जाने वाली लाइनें, `story.py` कौन सी लाइन पर कौन सा शॉट
- `upload.txt` टाइटल, डिस्क्रिप्शन, टैग, चैप्टर; `subtitles.srt`; `thumbnail.jpg`
- `b3d/` 3D सीन

## दोबारा बनाना
Mukta फ़ॉन्ट, ffmpeg, Python (voxcpm, faster-whisper, librosa, soundfile, scipy) और `bpy` चाहिए। `clips/<id>.mp4` Adobe Stock (फ्री लाइसेंस) और `m<id>` Mixkit के हैं, `sfx/` भी Mixkit से; ये, `b3d/tex/` और बाकी बड़ी फ़ाइलें git में नहीं हैं।

```
python tts.py && python cut.py && python align.py   # आवाज़: पूरे पैराग्राफ, फिर लाइनों में
python plan.py                                       # टाइमलाइन
bash b3d/all.sh && bash b3d/enc.sh                   # 3D सीन
python shot.py && python voice.py && python mix.py && python ass.py && python docs.py
python join.py && bash final.sh final.mp4
```
`clips/e1`, `clips/e2`: 599317288 और 298088261 पर 1516191212 (उड़ती धूल) screen-blend, opacity 0.8।
