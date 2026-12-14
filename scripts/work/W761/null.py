"""W761 random-deck null: Eye glyphs, the 74 head cards of B shuffled (c0 slots kept), matched P and k.
10 decks per trace at k = 0 plus 1 per (trace, keyword) (216 decisions), A = 37, both implementations. Seeds Random(761000 + cell index)."""
import json
import random
import sys
import time
from collections import Counter

import w761lib as V

OUT = V.TR.ROOT / 'results/work/W761'
R = int(sys.argv[1]) if len(sys.argv) > 1 else 10


def main():
    wires = V.TR.inputs()
    rows = []
    stats = Counter()
    redraw = 0
    t0 = time.perf_counter()
    ci = 0
    for conf in V.TR.configs():
        mat0, _ = V.events(conf, wires)
        B0 = mat0['B']
        n = len(mat0['Fi'])
        for word in [None] + list(V.WORDS):
            rng = random.Random(761000 + ci)
            ci += 1
            k = V.kstream(word, n)
            got = 0
            while got < (R if word is None else 1):
                head = list(B0[:74])
                rng.shuffle(head)
                B = head + list(B0[74:])
                if conf[1] == 1 and B[0] == wires[0][1]:
                    redraw += 1   # c1 frame: first glyph would equal its own predecessor
                    continue
                got += 1
                mat, ev = V.events(conf, wires, B=B)
                fam = V.families(ev)
                m1 = V.masks_inverse(fam, mat['Fi'], k)
                r1, n1, depth, sizes, used = V.bfs(m1, 37)
                evl = [e for seq in V.events_physical(mat, wires) for e in seq]
                r2, n2, wit = V.decide_cpp(mat['J'], k, evl, 37)
                if 'UNKNOWN' not in (r1, r2) and r1 != r2:
                    print('DISAGREEMENT', conf, word, r1, r2)
                    sys.exit(1)
                if wit is not None:
                    H = dict(wit)
                    for g in range(83):
                        H.setdefault(g, 0)
                    V.replay_witness(mat, wires, k, H, ev)
                stats[(r1, r2)] += 1
                rows.append((V.TR.label(conf), word or 'k0', r1, r2, n1, n2, depth))
            print(V.TR.label(conf), word, dict(stats), round(time.perf_counter() - t0, 1), flush=True)
    res = dict(R=R, redraws=redraw, verdicts={'/'.join(a): b for a, b in stats.items()}, rows=rows,
               wall_seconds=round(time.perf_counter() - t0, 1))
    (OUT / 'null.json').write_text(json.dumps(res, separators=(',', ':')) + '\n')
    print(res['verdicts'], res['wall_seconds'])


if __name__ == '__main__':
    main()
