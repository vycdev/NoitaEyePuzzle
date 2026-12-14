"""Planted nine-panel packets for Menu B engines (real panel lengths, c0 dealt, frame per start)."""
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w
from menu_b import CELLS

OUT = w.HERE / 'out'
LENS = [99, 103, 118, 102, 137, 124, 119, 120, 114]


def make(kind, j, ci, rng, texts):
    perms = np.frombuffer((OUT / 'dirs.bin').read_bytes(), dtype=np.uint8).reshape(-1, 83)
    assign, stop, orient, start = CELLS[ci]
    base = w.materials(stop)[0]
    dm = w.card_to_row(bytes(perms[j]), assign, base)
    msgs, expect = [], {}
    if kind == 'gap37':
        bank = rng.sample(range(1, 83), 37)
    elif kind == 'gap38':
        bank = rng.sample(range(1, 83), 38)
    for i, n in enumerate(LENS):
        frame = bytes([base[74 + i], 66, 5][:start])
        k = n - start
        if kind in ('EN', 'FI'):
            bk = w.BOOKS[kind + 'last']
            src = texts[kind]
            a = rng.randrange(len(src) - k)
            ranks = bytes(bk.index(c) + 1 for c in src[a:a + k])
        else:
            ranks = bytes(rng.choice(bank) for _ in range(k))
        g, _, top = w.physical(stop, orient, start, dm, ranks, encrypt=True)
        assert top is None
        msgs.append(list(frame + g))
    if kind == 'gap38':
        # expected fault: first time the 38th distinct rank appears over the packet
        seen = set()
        for i, m in enumerate(msgs):
            r = w.physical(stop, orient, start, dm, bytes(m))[0]
            for t, x in enumerate(r):
                if x not in seen and len(seen) == 37:
                    expect = dict(kind=2, panel=i, c=start + t)
                    break
                seen.add(x)
            if expect:
                break
    else:
        expect = dict(kind=0)
    return dict(messages=msgs, plant=dict(kind=kind, dir=j, cell=ci, expect=expect))


def main():
    rng = random.Random(7170)
    texts = w.kalevala()
    plants = []
    for kind in ('EN', 'FI', 'gap37', 'gap38'):
        j = rng.randrange(20000)
        ci = rng.randrange(16)
        p = make(kind, j, ci, rng, texts)
        (OUT / ('plant_%s.json' % kind)).write_text(json.dumps(p))
        plants.append(p['plant'])
    print(plants)


if __name__ == '__main__':
    main()
