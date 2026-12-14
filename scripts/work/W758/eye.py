"""W758 Eye decisions: 3 stops x 2 laws x 2 frames x 65536 delays, both implementations, Python audit."""
import json
import random
import subprocess
import sys
import time
from collections import Counter
from w758lib import *
from driver import packet, parse, HERE, exe

SCAN, CHECK = exe('scan'), exe('check')
WIDTHS = [27, 30, 37]
ND = 65536
CELLS = [(stop, law) for stop in (9, 82, 83) for law in 'RF']


def packets():
    rows = panels()
    dl = deal()
    pk = {}
    for frame in (1, 3):
        blocks = [(dl[stop][0], dl[stop][1], law, 0, ND) for stop, law in CELLS]
        pk[frame] = packet(83, WIDTHS, 2000000, frame_panels(rows, frame), blocks)
        (WORK / f'eye_pk_c{frame}.txt').write_text(pk[frame])
    return rows, dl, pk


def main():
    t0 = time.time()
    rows, dl, pk = packets()
    # implementation 1, two processes
    procs = {}
    for frame in (1, 3):
        f = open(WORK / f'eye_out_c{frame}.txt', 'w')
        procs[frame] = (subprocess.Popen([str(SCAN)], stdin=subprocess.PIPE, stdout=f, text=True), f, time.time())
        procs[frame][0].stdin.write(pk[frame]); procs[frame][0].stdin.close()
    times = {}
    for frame, (p, f, ts) in procs.items():
        assert p.wait() == 0
        f.close(); times[f'scan_c{frame}'] = round(time.time() - ts, 1)
    print('scan done', times, flush=True)
    # implementation 2, two processes
    procs = {}
    for frame in (1, 3):
        p = subprocess.Popen([str(CHECK), str(WORK / f'eye_out_c{frame}.txt')], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True)
        p.stdin.write(pk[frame]); p.stdin.close()
        procs[frame] = (p, time.time())
    check = {}
    for frame, (p, ts) in procs.items():
        out = p.stdout.read(); assert p.wait() == 0
        f = out.split(); check[f'c{frame}'] = dict(zip(f[0::2], map(int, f[1::2])))
        times[f'check_c{frame}'] = round(time.time() - ts, 1)
    print('check done', check, times, flush=True)
    # aggregate
    summary = []
    gfp = {}
    for frame in (1, 3):
        recs = [parse(l, 3) for l in open(WORK / f'eye_out_c{frame}.txt')]
        assert len(recs) == ND * len(CELLS)
        for bi, (stop, law) in enumerate(CELLS):
            rs = recs[bi * ND:(bi + 1) * ND]
            assert [r['d'] for r in rs] == list(range(ND))
            z = rs[0]
            pos = rs[1:]
            dec = {str(w): Counter(r['res'][i] for r in pos) for i, w in enumerate(WIDTHS)}
            summary.append(dict(
                stop=stop, law=law, frame=f'c{frame}',
                delay0=dict(clique=z['clique'], res=z['res'], overlap_events=z['ov']),
                positive=dict(decisions=dec, clique_hist=dict(sorted(Counter(r['clique'] for r in pos).items())),
                              overlap_min=min(r['ov'] for r in pos), overlap_hist=dict(sorted(Counter(r['ov'] for r in pos).items())),
                              overlap_lt38=sum(r['ov'] < 38 for r in pos)),
                distinct_graphs=len({r['gfp'] for r in rs}),
                max_branches=max(r['branches'] for r in rs)))
            for r in rs:
                gfp[(frame, stop, law, r['d'])] = (r['gfp'], r['ofp'])
    # alias stop 83 delay d == stop 82 delay d+1
    alias = dict(tested=0, equal=0)
    for frame in (1, 3):
        for law in 'RF':
            for d in range(ND - 1):
                alias['tested'] += 1
                alias['equal'] += gfp[(frame, 83, law, d)] == gfp[(frame, 82, law, d + 1)]
    # pure-Python audit: all 12 delay-0 cells plus 240 random settings
    rng = random.Random(758)
    audit = [(frame, stop, law, 0) for frame in (1, 3) for stop, law in CELLS]
    audit += [(rng.choice((1, 3)), *rng.choice(CELLS), rng.randrange(1, ND)) for _ in range(240)]
    match = 0
    ta = time.time()
    for frame, stop, law, d in audit:
        B, s = dl[stop]
        adj, best = graph(B, advance(s, d), law, frame_panels(rows, frame))
        match += gfp[(frame, stop, law, d)] == (fingerprint(adj), fingerprint(best))
    times['python_audit'] = round(time.time() - ta, 1)
    res = dict(cells=summary, check=check, alias=alias, audit=dict(settings=len(audit), match=match), times=times,
               total_seconds=round(time.time() - t0, 1))
    (OUT / 'eye.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res)[:3000])


if __name__ == '__main__':
    main()
