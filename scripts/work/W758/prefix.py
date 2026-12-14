"""Exact first impossible common prefix length h (payload glyphs per panel) at delay 0, 12 cells, widths 27/30/37."""
import json, time
from w758lib import *
from driver import packet, run, HERE, exe
rows = panels(); dl = deal()
out = []
t0 = time.time()
cache = {}
def decide(frame, stop, law, h, w):
    key = (frame, stop, law, h)
    if key not in cache:
        pans = [(b, g[:h]) for b, g in frame_panels(rows, frame)]
        B, s = dl[stop]
        cache[key] = run(exe('scan'), packet(83, [27, 30, 37], 2000000, pans, [(B, s, law, 0, 1)]), 3)[0]
    r = cache[key]
    return r['res'][[27, 30, 37].index(w)], r['clique'], r['branches']
for frame in (1, 3):
    for stop in (9, 82, 83):
        for law in 'RF':
            row = dict(frame=f'c{frame}', stop=stop, law=law)
            for w in (27, 30, 37):
                lo, hi = 1, min(len(g) for _, g in frame_panels(rows, frame))
                assert decide(frame, stop, law, hi, w)[0] in 'Nn'
                while lo < hi:  # smallest h with NO; feasibility is monotone in h
                    mid = (lo + hi) // 2
                    r = decide(frame, stop, law, mid, w)[0]
                    assert r != 'U'
                    if r in 'Nn':
                        hi = mid
                    else:
                        lo = mid + 1
                prev = decide(frame, stop, law, lo - 1, w)
                cur = decide(frame, stop, law, lo, w)
                assert prev[0] == 'Y' and cur[0] in 'Nn'
                row[str(w)] = dict(h=lo, how=cur[0], clique=cur[1])
            out.append(row)
            print(row, flush=True)
json.dump(dict(rows=out, graphs=len(cache), max_branches=max(v['branches'] for v in cache.values()), seconds=round(time.time()-t0,1)),
          open(OUT / 'prefix.json', 'w'), indent=1)
