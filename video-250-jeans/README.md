# ₹250 की जीन्स: हफ़्ते के बाज़ार का असली हिसाब

8 से 10 मिनट की हिंदी डॉक्यूमेंट्री-स्टाइल वीडियो (16:9)। कहानी घड़ी के साथ चलती है, शाम 5 बजे से रात 10 बजे तक।

- `script.txt` बोली जाने वाली लाइनें, `story.py` कौन सी लाइन पर कौन सा शॉट, `gfx/index.html` मोशन ग्राफ़िक्स
- `upload.txt` टाइटल, डिस्क्रिप्शन, चैप्टर, सोर्स, टैग; `subtitles.srt`; `thumbnail.jpg`

## दोबारा बनाना
Mukta फ़ॉन्ट, ffmpeg, Node + Playwright, Python (voxcpm, faster-whisper, librosa, soundfile, scipy, pillow) चाहिए।

- `clips/<id>.mp4` Pexels की हैं: `bash download_clip.sh <id>`। `clips/a<id>.mp4` Adobe Stock के फ्री वीडियो हैं, अपने अकाउंट से लाइसेंस करके रखें।
- `sfx/s<id>.wav` Mixkit से: `https://assets.mixkit.co/active_storage/sfx/<id>/<id>.wav`। `sfx/Indore.mp3` और `sfx/Heavy_Heart.mp3` Kevin MacLeod (incompetech.com, CC BY 4.0)।
- बड़ी फ़ाइलें और रेंडर git में नहीं हैं।

```
python tts.py && python cut.py && python align.py    # आवाज़: पूरे पैराग्राफ, फिर लाइनों में
mkdir -p audio && python plan.py && python voice.py  # टाइमलाइन, नैरेशन
python gfxlist.py && node gfx.js 0 1 && python shot.py
python mix.py && python ass.py && python docs.py && python join.py && bash final.sh final.mp4
```
`node gfxtest.js` हर ग्राफ़िक का आखिरी फ्रेम बनाता है और फ्रेम से बाहर जाता टेक्स्ट बताता है।
