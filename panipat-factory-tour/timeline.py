"""EDL. Times of `main` are seconds in the original vlog; everything is compiled to output frames."""
FPS = 30
HOOK = [(48.60, 51.85), (52.48, 57.05)]      # original dialogue used as the cold open
TITLE = 2.4
BODY = [(0.42, 134.95), (135.75, 152.03)]    # only one dead pause is removed
END = 4.6

def S(src, a, dur, grade, **k): return dict(src=src, a=a, dur=dur, grade=grade, **k)
W, Z = 'whip', 'zoom'

hook_shots = [
    S('2441', 19.0, 1.15, 'loom', speed=1.2, push=(1.0, 1.05)),
    S('main', 36.9, 1.0, 'mach', push=(1.05, 1.0)),
    S('2452', 1.5, 1.10, 'broll', speed=1.2, tout=W),
    S('2441', 10.6, 1.22, 'loom', speed=1.2, tin=W),
    S('main', 53.70, 2.25, 'show', push=(1.0, 1.06)),
    S('main', 4.35, None, 'gate', tin=Z),            # fills to the end of the hook
]
title_shots = [S('2441', 12.6, TITLE, 'loom', speed=1.2, push=(1.12, 1.0), dim=(.42, 7), tin=Z, tout=Z)]

# (start, end) on the original vlog clock -> covering shot
over = [
    (8.60, 10.30, S('main', 80.25, 0, 'show', push=(1.0, 1.06), tin=W)),
    (14.30, 15.65, S('2455', 11.0, 0, 'broll', speed=1.2, tin=W)),
    (15.65, 16.72, S('main', 62.05, 0, 'show', push=(1.06, 1.0))),
    (16.72, 17.85, S('main', 65.00, 0, 'show', push=(1.0, 1.06))),
    (17.85, 19.05, S('2449', 3.3, 0, 'broll', speed=1.2)),
    (19.05, 20.95, S('2455', 18.4, 0, 'broll', speed=1.2, tout=W)),
    # factory montage (the vlog itself is silent here)
    (24.55, 26.55, S('main', 24.95, 0, 'mach', push=(1.0, 1.05), tin=Z)),
    (26.55, 28.85, S('2441', 8.5, 0, 'loom', speed=1.2, tin=W)),
    (28.85, 31.05, S('main', 31.0, 0, 'mach', push=(1.0, 1.05))),
    (31.05, 33.35, S('2441', 13.0, 0, 'loom', speed=1.2, tin=Z)),
    (33.35, 35.65, S('main', 36.2, 0, 'mach', push=(1.06, 1.0))),
    (35.65, 36.65, S('2454', 0.0, 0, 'broll', speed=1.2, x=.36, tin=W)),
    (36.65, 37.75, S('2454', 2.75, 0, 'broll', speed=1.2, x=.42)),
    (37.75, 39.15, S('2455', 28.3, 0, 'broll', speed=1.2)),
    (39.15, 40.80, S('2454', 6.95, 0, 'broll', speed=1.2, tout=W)),
    (42.20, 44.20, S('2441', 19.8, 0, 'loom', speed=1.2, tin=W, tout=W)),
    (52.45, 53.70, S('2449', 0.0, 0, 'broll', speed=1.2)),
    (63.35, 64.85, S('main', 140.15, 0, 'show', push=(1.5, 1.42), cx=.88, cy=.12)),
    (66.35, 68.30, S('main', 62.30, 0, 'show', push=(1.0, 1.10), tin=Z)),
    (91.10, 93.60, S('2452', 2.4, 0, 'broll', speed=1.2, tin=W, tout=W)),
    (141.65, 144.10, S('2455', 5.3, 0, 'broll', speed=1.2, x=.55, tin=W, tout=W)),
]
end_shots = [
    S('main', 107.6, 1.0, 'show', push=(1.0, 1.06), tin=W),
    S('main', 84.6, 1.0, 'show', push=(1.0, 1.05)),
    S('2455', 12.6, 0.9, 'broll', speed=1.2, tout=Z),
    S('main', 10.0, END - 2.9, 'gate', push=(1.0, 1.05), dim=(.30, 24), tin=Z, fout=12),
]
def grade_at(t): return 'gate' if t < 24.6 else 'mach' if t < 40.8 else 'stair' if t < 49.6 else 'show'

fr = lambda x: int(round(x * FPS))
def compile_():
    shots, audio = [], []            # audio: (src_a, src_b, out_t)
    pos = 0
    def put(s, n): 
        nonlocal pos
        if n > 0: shots.append({**s, 'n': n, 'out': pos}); pos += n
    t = 0
    for a, b in HOOK: audio.append((a, b, t / FPS)); t += fr(b - a)
    for s in hook_shots: put(s, fr(s['dur']) if s['dur'] else t - pos)
    for s in title_shots: put(s, fr(s['dur']))
    marks = {'title': t / FPS, 'body': pos / FPS}; bodymap = []
    for a, b in BODY:
        o0 = pos; bodymap.append((a, b, o0 / FPS)); audio.append((a, b, o0 / FPS))
        f = lambda x: o0 + fr(x - a)
        cur = a
        for oa, ob, s in [o for o in over if a <= o[0] < b] + [(b, b, None)]:
            # split plain vlog where the lighting (grade) changes
            for cut in [24.6, 40.8, 49.6]:
                if cur < cut < oa: put(S('main', cur, 0, grade_at(cur)), f(cut) - pos); cur = cut
            put(S('main', a + (pos - o0) / FPS, 0, grade_at(cur + .01)), f(oa) - pos)
            if s: put(s, f(ob) - pos); cur = ob
    marks['end'] = pos / FPS
    for s in end_shots: put(s, fr(s['dur']))
    marks['total'] = pos / FPS
    # a whip needs both sides of the cut blurred
    for x, y in zip(shots, shots[1:]):
        if y.get('tin') == W: x.setdefault('tout', W)
        if x.get('tout') == W: y.setdefault('tin', W)
    return shots, audio, marks, bodymap
def to_out(t, bodymap):
    for a, b, o in bodymap:
        if a - .2 <= t <= b: return o + max(t, a) - a
    return bodymap[1][2]
if __name__ == '__main__':
    sh, au, m, bm = compile_()
    for s in sh: print(f"{s['out']/FPS:7.2f} {s['n']/FPS:5.2f} {s['src']:5} {s['a']:7.2f} {s['grade']} {s.get('tin')} {s.get('tout')}")
    print(m, bm)
