"""W717 Menu A: literal registry keywords, full traces with two independent decoders."""
import hashlib
import json
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w

OUT = w.HERE / 'out'
CELLS = list(product((9, 82), ('gather', 'scatter'), (1, 3)))  # assignment handled with directory


def tau_window(stop, orient, start, dm, e1, w1):
    """Engine-2 decks before c29 and c37 for E1 and W1; count leading and total fixed window glyphs."""
    res = []
    for lo, hi in w.WINDOWS:
        p1 = w.positions(stop, orient, start, dm, e1[:lo])
        p2 = w.positions(stop, orient, start, dm, w1[:lo])
        if p1[2] is not None or p2[2] is not None:
            res.append(None)
            continue
        fixed = [p1[1][e1[c]] == p2[1][e1[c]] for c in range(lo, hi + 1)]
        lead = next((i for i, f in enumerate(fixed) if not f), len(fixed))
        res.append((lead, sum(fixed)))
    return res


def main():
    t0 = time.time()
    msgs = w.messages()
    kws = w.literal_keywords()
    dirs = {}   # (assign, stop, perm-derived dirmap) dedupe
    progs = []
    for kw, origin in kws.items():
        for cons in ('columnar', 'numericmix'):
            perm = w.columnar(kw) if cons == 'columnar' else w.numericmix(kw)
            for assign in ('label', 'deck'):
                for stop, orient, start in CELLS:
                    progs.append((kw, cons, assign, stop, orient, start, perm))
    seen = {}
    rows = []
    readings = []
    stats = Counter()
    best = dict(width=99, pre27=0, pre30=0, run27=0, run30=0)
    for kw, cons, assign, stop, orient, start, perm in progs:
        base = w.materials(stop)[0]
        dm = w.card_to_row(perm, assign, base)
        key = (dm, stop, orient, start)
        stats['programs'] += 1
        if key in seen:
            stats['alias_programs'] += 1
            continue
        seen[key] = (kw, cons, assign)
        affine = w.is_affine(perm)
        stats['affine_W693_alias'] += affine
        union = set()
        top = None
        panels = []
        dig = hashlib.sha256()
        for i, m in enumerate(msgs):
            r1, d1, t1 = w.physical(stop, orient, start, dm, m)
            r2, p2, t2 = w.positions(stop, orient, start, dm, m)
            assert r1 == r2 and t1 == t2 and w.inverse(p2) == d1
            if t1 is None:
                g, _, _ = w.positions(stop, orient, start, dm, r1, encrypt=True)
                assert m[:start] + g == m  # exact re-encryption of the panel incl. frame
            elif top is None:
                top = (w.NAMES[i], t1)
            dig.update(bytes([len(r1)]) + r1)
            union.update(r1)
            pan = {'w': len(set(r1)), 'top': t1}
            for n in (27, 30):
                runs = w.runs_le(r1, n)
                pan['pre%d' % n] = runs[0][1]
                pan['run%d' % n] = max(b - a for a, b in runs)
                complete = t1 is None and runs[0][1] == len(r1)
                pan['full%d' % n] = complete
                for a, b in runs:
                    if b - a >= 20 or (complete and b - a == len(r1)):
                        for bname, bk in w.BOOKS.items():
                            if len(bk) == n:
                                readings.append(dict(kw=kw, cons=cons, assign=assign, stop=stop, orient=orient,
                                                     start=start, panel=w.NAMES[i], book=bname, c=start + a,
                                                     text=''.join(bk[x - 1] for x in r1[a:b])))
            panels.append(pan)
        tw = tau_window(stop, orient, start, dm, msgs[0], msgs[1])
        stats['top_programs'] += top is not None
        width = len(union)
        stats['width_le37'] += width <= 37 and top is None
        stats['full_panels27'] += sum(p['full27'] for p in panels)
        stats['full_panels30'] += sum(p['full30'] for p in panels)
        for f in ('pre27', 'pre30', 'run27', 'run30'):
            best[f] = max(best[f], max(p[f] for p in panels))
        best['width'] = min(best['width'], width)
        rows.append(dict(kw=kw, origin=kws[kw], cons=cons, assign=assign, stop=stop, orient=orient, start=start,
                         affine=affine, width=width, panel_widths=[p['w'] for p in panels],
                         top=top, pre27=max(p['pre27'] for p in panels), pre30=max(p['pre30'] for p in panels),
                         run27=max(p['run27'] for p in panels), run30=max(p['run30'] for p in panels),
                         tau=tw, digest=dig.hexdigest()[:16]))
    tau_lead = Counter()
    tau_total = Counter()
    for r in rows:
        for k, v in enumerate(r['tau']):
            if v is not None:
                tau_lead[(k, v[0])] += 1
                tau_total[(k, v[1])] += 1
    stats['distinct_programs'] = len(rows)
    stats['distinct_traces'] = len({r['digest'] for r in rows})
    stats['keywords'] = len(kws)
    res = dict(stats=dict(stats), best=best,
               panel_width_min=[min(r['panel_widths'][i] for r in rows) for i in range(9)],
               packet_width=dict(sorted(Counter(r['width'] for r in rows).items())),
               tau_leading=sorted([[k, v, n] for (k, v), n in tau_lead.items()]),
               tau_total=sorted([[k, v, n] for (k, v), n in tau_total.items()]),
               rejoin_all17=sum(1 for r in rows if r['tau'][0] and r['tau'][1] and r['tau'][0][0] == 4 and r['tau'][1][0] == 13),
               readings=len(readings), seconds=round(time.time() - t0, 1))
    (OUT / 'menu_a.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    with (OUT / 'menu_a_rows.jsonl').open('w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with (OUT / 'menu_a_readings.jsonl').open('w', encoding='utf-8') as f:
        for r in readings:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps(res, ensure_ascii=False))


if __name__ == '__main__':
    main()
