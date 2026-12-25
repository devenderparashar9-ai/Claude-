"""Shot renderer: decodes each shot with ffmpeg, applies grade / push-in / cut transitions, writes 1080x1920 segments."""
import subprocess, numpy as np, cv2, os
from multiprocessing import Pool
W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(1)

def lut(gain, gamma=1.0, contrast=0.0):
    x = np.linspace(0, 1, 256)
    y = np.clip(x, 0, 1) ** gamma
    s = y * y * (3 - 2 * y)                    # soft S-curve
    y = y * (1 - contrast) + s * contrast
    y *= gain
    k = .88                                    # highlight shoulder, never clips hard
    y = np.where(y > k, k + (1 - k) * np.tanh((y - k) / (1 - k)), y)
    return np.clip(y * 255, 0, 255).astype(np.uint8)

GRADES = {  # B, G, R gains
    'gate':  ((1.00, 1.00, 1.01), 0.98, .10),
    'mach':  ((0.99, 0.985, 1.02), 0.96, .12),
    'stair': ((1.05, 0.985, 1.01), 0.92, .10),
    'show':  ((1.17, 0.965, 1.00), 1.02, .12), # removes the yellow-green cast of the basement lights
    'broll': ((1.00, 0.995, 1.01), 1.00, .08),
    'loom':  ((1.00, 0.985, 1.02), 0.92, .10),
}
def make_luts(g):
    gains, gm, c = GRADES[g]
    return np.dstack([lut(k, gm, c) for k in gains]).astype(np.uint8).reshape(1, 256, 3)

def dirblur(im, n, horiz=True):
    n = int(n)
    if n < 3: return im
    return cv2.blur(im, (n, 1) if horiz else (1, n), borderType=cv2.BORDER_REFLECT)

def zoom(im, z, cx=.5, cy=.5):
    if abs(z - 1) < 1e-4: return im
    w, h = W / z, H / z
    x, y = (W - w) * cx, (H - h) * cy
    M = np.float32([[1 / z, 0, x], [0, 1 / z, y]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)

def render(job):
    i, s, paths, out = job
    n = s['n']; src = s['src']; sp = s.get('speed', 1.0)
    if src == 'main':
        vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.55:5:5:0"
    else:
        x = s.get('x', .5)
        vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=-2:{H}:flags=lanczos,crop={W}:{H}:(iw-{W})*{x}:0,unsharp=5:5:{0.5 if src in('2441','2455') else 0.2}:5:5:0"
    dec = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-threads', '2', '-ss', f"{s['a']:.4f}", '-t', f"{n/FPS*sp+.4:.4f}", '-i', paths[src],
        '-an', '-vf', vf, '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '9', '-threads', '2',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '30000', out], stdin=subprocess.PIPE)
    L = make_luts(s['grade']); last = None; short = 0
    p0, p1 = s.get('push', (1, 1)); tin, tout = s.get('tin'), s.get('tout'); K = 5
    for f in range(n):
        b = dec.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        else: short += 1
        im = cv2.LUT(last, L)
        z = p0 + (p1 - p0) * (f / max(1, n - 1))
        for t, k in ((tin, 1 - f / K), (tout, 1 - (n - 1 - f) / K)):
            if not t or k <= 0: continue
            if t == 'zoom': z *= 1 + .22 * k * k
        im = zoom(im, z, s.get('cx', .5), s.get('cy', .5))
        for t, k in ((tin, 1 - f / K), (tout, 1 - (n - 1 - f) / K)):
            if not t or k <= 0: continue
            if t == 'whip':
                im = dirblur(im, 1 + 300 * k * k)
            elif t == 'zoom': im = cv2.GaussianBlur(im, (0, 0), 1 + 7 * k)
        if s.get('dim'): im = cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), s['dim'][1]) if s['dim'][1] else im, alpha=s['dim'][0])
        for d, k in ((s.get('fin'), f), (s.get('fout'), n - 1 - f)):
            if d and k < d: im = cv2.convertScaleAbs(im, alpha=k / d)
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
    return i, short

def render_all(shots, paths, outdir, only=None):
    os.makedirs(outdir, exist_ok=True)
    jobs = [(i, s, paths, f'{outdir}/{i:03d}.mp4') for i, s in enumerate(shots) if only is None or i in only]
    with Pool(4) as p:
        for i, short in p.imap_unordered(render, jobs):
            if short > 1: print('WARN shot', i, 'short by', short, 'frames')
    with open(f'{outdir}/list.txt', 'w') as f:
        f.writelines(f"file '{i:03d}.mp4'\n" for i in range(len(shots)))
