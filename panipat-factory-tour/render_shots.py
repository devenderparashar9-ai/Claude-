import sys, glob, engine, timeline
if __name__ == '__main__':
    up, br, out = sys.argv[1:4]
    only = {int(x) for x in sys.argv[4:]} or None      # optional shot numbers: re-render just those
    p = {'main': glob.glob(up + '/d87*')[0]}
    for n in ('2441', '2455'): p[n] = glob.glob(f'{up}/*{n}*')[0]
    for n in ('2449', '2452', '2454'): p[n] = f'{br}/{n}.mp4'     # HLG 4K -> SDR conversions
    engine.render_all(timeline.compile_()[0], p, out, only)
    print('done')
