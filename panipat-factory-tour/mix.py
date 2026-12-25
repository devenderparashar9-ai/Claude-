"""Voice clean-up + ducked music + SFX + loom ambience -> mix.wav"""
import sys, subprocess, numpy as np
from timeline import compile_, to_out, FPS
SR = 48000
an, mus, voice_out, mix_out = sys.argv[1:5]     # an: folder with v48.wav + b-roll audio; mus: music/sfx folder; 
def load(path, ch=2, af=None):
    c = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
shots, audio, m, bm = compile_()
N = int(m['total'] * SR)
raw = load(f'{an}/v48.wav', 1, f"highpass=f=85,arnndn=m={an}/../rn.rnnn:mix=0.75,"
    "acompressor=threshold=-21dB:ratio=3:attack=4:release=140:makeup=1,alimiter=limit=0.9:level=disabled:latency=1,"
    "equalizer=f=280:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2.5,deesser=i=0.35:m=0.5:f=0.5,treble=g=-1.5:f=9500")[:, 0]
assert np.isfinite(raw).all() and np.abs(raw).max() < 4      # the vlog's AAC decodes far above 0 dBFS in places
v = np.zeros(N); fade = int(.012 * SR)
for a, b, o in audio:
    x = raw[int(a * SR):int(b * SR)].copy(); e = min(fade, len(x) // 2)
    x[:e] *= np.linspace(0, 1, e); x[-e:] *= np.linspace(1, 0, e)
    p = int(o * SR); x = x[:N - p]; v[p:p + len(x)] += x
# slow leveller: brings quieter speakers up to the same loudness
def env(x, ms):
    k = int(SR * ms / 1000); return np.sqrt(np.convolve(np.pad(x * x, (k // 2, k - k // 2 - 1), 'edge'), np.ones(1) if k < 2 else np.ones(k) / k, 'valid')) if k < 4000 else np.sqrt(np.maximum(boxf(x * x, k), 0))
def boxf(x, k):
    c = np.cumsum(np.concatenate([[0], np.pad(x, (k // 2, k - k // 2 - 1), 'edge')])); return (c[k:] - c[:-k]) / k
slow = np.sqrt(np.maximum(boxf(v * v, int(1.6 * SR)), 1e-12)); act = slow > 10 ** (-38 / 20)
g = np.where(act, np.clip(10 ** (-19 / 20) / slow, .5, 2.2), 1.0); g = boxf(g, int(.5 * SR)); v *= g
speech = np.sqrt(np.maximum(boxf(v * v, int(.12 * SR)), 0)) > 10 ** (-36 / 20)
hold = boxf(speech.astype(float), int(.9 * SR)) > .01                       # bridges gaps between words
duck = boxf(hold.astype(float), int(.35 * SR))                              # 1 = someone is talking
# --- music: track re-entered so its drop lands on the title and on the factory montage
t = load(f'{mus}/mu33.mp3'); DROP = 12.0
bed = np.zeros((N, 2))
def lay(t_in, out, end, fi=.05, fo=.6):
    n = min(int((end - out) * SR), len(t) - int(t_in * SR)); x = t[int(t_in * SR):int(t_in * SR) + n].copy()
    a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]
    p = int(out * SR); bed[p:p + n] += x[:N - p]
mont = to_out(24.55, bm)
lay(DROP - m['title'], 0, m['title'] + .3, .3, .3)                          # builds under the hook, drops on the title
lay(DROP, m['title'], mont - DROP + .4, .01, 2.0)
lay(0, mont - DROP, mont + .05, .5, .05)
lay(DROP, mont, mont + 78, .01, 2.0)
tail = 94.0 - (m['total'] - (mont + 76))                                    # track's natural ending = end of video
lay(tail, mont + 76, m['total'], 2.0, 1.2)
bed *= (10 ** (-9 / 20) * (1 - duck) + 10 ** (-24.5 / 20) * duck)[:, None]
# --- effects
fx = np.zeros((N, 2))
def hit(name, at, db, lead=0):
    x = load(f'{mus}/sf{name}.mp3'); p = max(0, int((at - lead) * SR)); x = x[:max(0, N - p)]; fx[p:p + len(x)] += x * 10 ** (db / 20)
def peak_t(name):
    x = np.abs(load(f'{mus}/sf{name}.mp3')).max(1); return float(np.argmax(boxf(x, 960)) / SR)
P = {k: peak_t(k) for k in ('1489', '1490', '1492', '2903')}
w = ['1489', '1490', '1492']; j = 0
for s in shots:
    at = s['out'] / FPS
    if s.get('tin') == 'whip': hit(w[j % 3], at, -17, P[w[j % 3]]); j += 1
    elif s.get('tin') == 'zoom': hit('1492', at, -17, P['1492'])
hit('2903', m['title'], -11, P['2903']); hit('2903', mont, -16, P['2903'])
# real loom ambience under the (originally silent) factory montage and factory cutaways
loom = load(f'{an}/a2441.wav'); loom = loom[int(10 * SR):int(24 * SR)]; loom = np.vstack([loom, loom[::-1]]); 
loom = loom * (10 ** (-20 / 20) / np.sqrt((loom ** 2).mean()))
for a, b, db in ((24.55, 40.8, -9), (42.2, 44.2, -16)):
    p, q = int(to_out(a, bm) * SR), int(to_out(b, bm) * SR); x = loom[:q - p] * 10 ** (db / 20); e = int(.25 * SR)
    x[:e] *= np.linspace(0, 1, e)[:, None]; x[-e:] *= np.linspace(1, 0, e)[:, None]; fx[p:p + len(x)] += x
mix = v[:, None] + bed + fx
def save(x, path, af=None):
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-'] + (['-af', af] if af else []) + ['-ar', str(SR), '-c:a', 'pcm_s24le', path]
    subprocess.run(c, input=x.astype(np.float32).tobytes(), check=True)
save(np.repeat(v[:, None], 2, 1), voice_out)
save(mix, mix_out, 'alimiter=limit=0.8:attack=4:release=60:level=disabled:latency=1,volume=1.5dB,alimiter=limit=0.79:attack=3:release=50:level=disabled:latency=1')
sp = duck > .95
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print('voice vs bed while talking: %.1f dB vs %.1f dB' % (db(v[sp & speech]), db(bed[sp].mean(1))), '| speech share', round(sp.mean(), 2), '| montage at', round(mont, 2))
