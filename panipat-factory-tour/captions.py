"""Hindi captions (corrected by hand against the audio) -> captions.ass + subtitles.srt.  *word* = gold."""
import sys
from timeline import compile_, to_out, HOOK, FPS
CONTACT = ''        # e.g. '98765 43210' -> stays at the top of the frame for the whole video
C = [ # start, end (vlog clock), text
(0.45,1.45,'नमस्कार *दोस्तों*'),(1.45,3.25,'इस समय हम लोग मौजूद हैं *नोएडा* में'),(3.30,4.70,'और आज हम आपको लेकर आए हैं'),(4.70,6.95,'नोएडा में *पानीपत होलसेल मार्केट* में'),
(7.05,8.05,'बिल्कुल *सही सुना*'),(8.05,10.95,'आपने *बरखा इंटरनेशनल* का नाम तो सुना ही होगा'),(10.98,12.60,'वो अब *नोएडा* में आ गए हैं'),(12.60,14.25,'*पानीपत होलसेल मार्केट* के नाम से'),
(14.45,15.95,'और यहाँ पर आपको'),(15.98,17.90,'*डोरमैट, कारपेट*, सब कुछ'),(17.92,20.75,'आपको वही *फैक्ट्री रेटों* पर मिलने वाला है'),(20.95,22.75,'अब चलिए, मैं आपको लेकर चलती हूँ'),(22.78,24.60,'सीधा *फैक्ट्री आउटलेट* में'),
(40.88,42.20,'तो जैसे कि आप लोगों ने देखा'),(42.22,44.35,'*फैक्ट्री आउटलेट* अभी आपने देख लिया है'),(44.45,46.60,'अब मैं आपको सीधा लेकर आ गई हूँ'),(46.62,47.45,'*बेसमेंट* में'),(47.50,48.95,'और यहाँ आकर आपको बिल्कुल'),(48.96,51.85,'ऐसा लगेगा कि आप आ गए हैं'),(51.88,53.72,'कहाँ पर? *पानीपत के अंदर*'),
(53.75,55.55,'लेकिन रुकिए, *पानीपत नहीं*'),(55.57,57.00,'क्योंकि ये है *नोएडा*'),(57.05,58.70,'यहाँ पर अगर हम लोग बात करें'),(58.72,60.65,'तो आप देख सकते हैं, इधर आपको'),(60.70,63.25,'बड़े-बड़े साइज़ के *कारपेट* मिलेंगे'),(63.35,65.10,'*रोल के रोल* मिलेंगे'),(65.25,66.85,'अगर हम लोग बात करें *मैट* की'),(66.90,69.35,'तो मात्र *₹70* से शुरू हो जाएँगे'),
(69.90,71.15,'और यहाँ पर आप देखें'),(71.17,73.20,'इस *सेक्शन* में अगर हम आते हैं'),(73.60,75.72,'तो यहाँ पर आपको *बुक फोल्ड* का'),(75.74,77.75,'*बहुत सारे सेक्शन* देखने को मिलेंगे'),(78.15,81.75,'और ये देखें जी, *बरखा इंटरनेशनल*'),
(82.20,83.65,'और यहाँ पर *वेडिंग* के समय पर'),(83.68,85.75,'वेडिंग में भी आपको बहुत सारे'),(85.77,87.50,'*ऑप्शन, वैरायटी* मिलने वाली है'),(87.95,90.55,'यानी कि यहाँ पर इतनी ज़ोरों-शोरों से'),(90.60,92.35,'जो *पानीपत जाने* में आपको'),(92.37,94.05,'*₹2,000 से ₹3,000* लगते थे'),(94.10,96.90,'अब आपके बहुत सारे *पैसे बचने* वाले हैं'),
(97.45,99.30,'और ये देखिए जी, कितना प्यारा'),(99.32,100.65,'*वेडिंग सेट*'),(101.30,103.95,'ये देखिए, जो मार्केट में *होलसेल रेटों* में ही'),(103.98,106.15,'आपको *₹10,000* का मिल रहा है'),(106.55,108.95,'यहाँ पर आपको *द बेस्ट प्राइस* के अंदर मिलेगा'),(109.30,111.40,'और यहाँ पर और भी *बहुत कुछ* है'),
(111.80,113.85,'*दिए गए नंबर* पर आप लोग कॉल कर सकते हैं'),(113.90,116.60,'अगर आप सोच रहे हैं आपको *पानीपत नहीं*…'),(116.70,118.20,'अब आप और ये देखिए'),
]
M = [ # filled after the second, closer listening pass of the two-person part
(118.55,121.00,'हमने ख़ुद ही यहाँ पर अपनी *ओपनिंग* करी है जी'),(121.02,122.00,'और ये हमारा ही *जॉइंट वेंचर* है'),(122.02,123.95,'*पानीपत होलसेल मार्केट* प्राइवेट लिमिटेड'),(123.97,125.20,'*नोएडा* में'),
(125.45,127.35,'और यहाँ पर आप देख सकते हैं'),(127.37,128.70,'तो इस तरह के *बहुत सारे* हैं'),
(130.60,132.35,'हाँ जी, और *सारी आइटम* मिल जाएगी आपको'),(132.40,134.80,'ओके, और ये देखिए जी'),
]
E_ = [
(135.95,137.45,'एक तो ये देखा ही है आपने'),(137.48,139.40,'हाँ जी, ये भी हमने दिखाया'),(139.42,141.60,'*कारपेट* हम लोगों ने वहाँ पर दिखा दिए हैं'),(141.62,144.65,'और *फैक्ट्री आउटलेट* हम आपको विज़िट करवा ही चुके हैं'),(144.75,146.20,'और ये देखिए जी'),(146.30,148.55,'तो यहाँ पर आपको *बहुत कुछ* मिलेगा'),(148.58,150.28,'सीधा *फैक्ट्री आउटलेट* से मिलेगा'),(150.32,152.00,'*दिए गए नंबर* पर कॉल करिए'),
]
HC = [(48.60,50.30,'आपको बिल्कुल *ऐसा लगेगा*'),(50.32,51.85,'कि आप आ गए हैं'),(52.50,53.72,'*पानीपत* के अंदर'),(53.75,55.55,'लेकिन रुकिए, *पानीपत नहीं*'),(55.57,57.03,'क्योंकि ये है *नोएडा!*')]

shots, audio, m, bm = compile_()
def hook_out(t):
    o = 0
    for a, b in HOOK:
        if t <= b + .01: return o + max(0, t - a)
        o += b - a
rows = [(hook_out(a), hook_out(b), t) for a, b, t in HC] + [(to_out(a, bm), to_out(b, bm), t) for a, b, t in C + M + E_]
tc = lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def srt(t): ms = int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
GOLD, WHITE = r'{\c&H2FC4FF&}', r'{\c&HFFFFFF&}'
def gold(t):
    out, on = '', False
    for ch in t:
        if ch == '*': on = not on; out += GOLD if on else WHITE
        else: out += ch
    return out
def wrap(t, lim=21):                     # balanced two-line break, never inside a gold phrase if avoidable
    n = len(t.replace('*', ''))
    if n <= lim: return t
    best = None
    for i, ch in enumerate(t):
        if ch == ' ':
            l = len(t[:i].replace('*', '')); cost = abs(l - n / 2) + (6 if t[:i].count('*') % 2 else 0)
            if best is None or cost < best[0]: best = (cost, i)
    return t[:best[1]] + r'\N' + t[best[1] + 1:]
ev = []
def add(layer, a, b, style, txt): ev.append(f"Dialogue: {layer},{tc(a)},{tc(b)},{style},,0,0,0,,{txt}")
Y = 1470
for a, b, t in rows:
    add(2, a, b, 'Cap', rf"{{\move(540,{Y+26},540,{Y},0,170)\fad(120,80)}}" + gold(wrap(t)))
# chapter tags, upper left, on a thin gold rule
def tag(a, b, en):
    add(1, a, b, 'Tag', rf"{{\move(40,250,78,250,0,260)\fad(180,180)}}{en}")
    add(1, a, b, 'Shape', rf"{{\fad(180,180)\move(56,226,56,226)\p1}}m 0 0 l 7 0 l 7 52 l 0 52{{\p0}}")
o = lambda t: to_out(t, bm)
tag(o(24.7), o(31.0), 'MANUFACTURING UNIT'); tag(o(31.05), o(35.6), 'WEAVING & EMBROIDERY'); tag(o(35.7), o(40.7), 'STITCHING & FINISHING')
tag(o(49.7), o(53.6), 'BASEMENT SHOWROOM'); tag(o(58.8), o(65.2), 'CARPETS & MATS'); tag(o(74.2), o(77.8), 'BOOK FOLD COLLECTION')
tag(o(82.2), o(87.6), 'WEDDING COLLECTION'); tag(o(98.3), o(101.2), 'WEDDING SET'); tag(o(118.8), o(124.8), 'JOINT VENTURE  |  NOIDA')
# prices: only figures that are spoken in the vlog
def price(a, b, big, small):
    add(1, a, b, 'Shape', r"{\fad(120,120)\pos(540,470)\an5\c&H14100C&\alpha&H38&\p1}m 0 0 l 760 0 l 760 280 l 0 280{\p0}")
    add(1, a, b, 'Shape', r"{\fad(120,120)\pos(540,334)\an5\p1}m 0 0 l 760 0 l 760 8 l 0 8{\p0}")
    add(3, a, b, 'Price', rf"{{\pos(540,440)\fad(120,120)\fscx88\fscy88\t(0,200,\fscx100\fscy100)}}{big}")
    add(3, a, b, 'PriceS', rf"{{\pos(540,550)\fad(160,120)}}{small}")
price(o(67.35), o(69.35), '₹70', 'से शुरू  •  मैट')
price(o(92.45), o(94.1), '₹2,000–3,000', 'पानीपत जाने का ख़र्च')
price(o(104.4), o(106.2), '₹10,000', 'मार्केट का होलसेल रेट')
# title + end card
a, b = m['title'], m['body']
def card(a, b, l1, l2, l3, l4):
    add(3, a + .08, b, 'T1', rf"{{\move(540,850,540,820,0,350)\fad(180,160)}}{l1}")
    add(3, a + .20, b, 'T2', rf"{{\move(540,985,540,960,0,350)\fad(180,160)}}{l2}")
    add(3, a + .30, b, 'Shape', r"{\an5\pos(540,1055)\fad(200,160)\fscx0\t(0,380,\fscx100)\p1}m 0 0 l 560 0 l 560 6 l 0 6{\p0}")
    add(3, a + .42, b, 'T3', rf"{{\move(540,1155,540,1135,0,300)\fad(200,160)}}{l3}")
    if l4: add(3, a + .55, b, 'T4', rf"{{\pos(540,1225)\fad(200,160)}}{l4}")
card(a, b, 'PANIPAT', 'WHOLESALE MARKET', 'अब *नोएडा* में'.replace('*नोएडा*', GOLD + 'नोएडा' + WHITE), 'MANUFACTURING TO WHOLESALE')
card(m['total'] - 1.7, m['total'], 'PANIPAT', 'WHOLESALE MARKET', 'PVT. LTD.  •  NOIDA', '')
if CONTACT:
    add(4, 0, m['total'], 'Num', rf"{{\pos(540,120)}}{CONTACT}")
def st(n, font, size, col, bord, sh, al, sp=0, back='&H90000000', bold=0):
    return f"Style: {n},{font},{size},{col},{col},&H00140E0A,{back},{bold},0,0,0,100,100,{sp},0,1,{bord},{sh},{al},60,60,60,1"
styles = [st('Cap','Mukta ExtraBold',108,'&H00FFFFFF',4.5,3,5), st('Tag','Mukta ExtraBold',56,'&H00FFFFFF',2,2,4,3), st('Shape','Mukta',20,'&H002FC4FF',0,0,7),
    st('Price','Mukta ExtraBold',165,'&H002FC4FF',0,2,5), st('PriceS','Mukta',74,'&H00FFFFFF',0,2,5,0,bold=1), st('T1','Anton',250,'&H00FFFFFF',0,5,5,8), st('T2','Anton',104,'&H002FC4FF',0,4,5,5),
    st('T3','Mukta ExtraBold',128,'&H00FFFFFF',0,3,5), st('T4','Mukta',54,'&H00FFFFFF',0,2,5,6,bold=1), st('Num','Mukta ExtraBold',72,'&H00FFFFFF',5,3,5)]
open(sys.argv[1], 'w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    + '\n'.join(styles) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + '\n'.join(ev) + '\n')
open(sys.argv[2], 'w').write('\n'.join(f"{i}\n{srt(a)} --> {srt(b)}\n{t.replace('*','')}\n" for i, (a, b, t) in enumerate(rows, 1)))
for (a, b, t), (c, d, u) in zip(rows, rows[1:]): assert b <= c + .02 and b > a, (t, u)
