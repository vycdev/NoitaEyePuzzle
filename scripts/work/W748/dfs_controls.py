"""Full-size controls for the certificate search: nine-panel EN/FI Kalevala plants (37 ranks, copied
returns, different tails; must never come out empty) and split-tail plants (E and W possible, A not)."""
import json
import random
import sys
import time

import w748data as d
from w748lib import GEN
import controls_full as cf
import sat_controls as sc
from check import replay_witness


def run(inst, cap_s, name):
    cert = str(GEN / name)
    res = inst.run(10**12, cap_s, cert)
    out = dict(status=res['status'], nodes=res['nodes'], cpu=res['cpu'])
    if res['status'] == 1:
        bits = {r: b for r, b in enumerate(res['bits']) if b >= 0}
        _, used = replay_witness(inst.phys, inst.wires, inst.copies, bits, inst.cap)
        out['used'] = used
    if res['status'] in (0, 1):
        t0 = time.time()
        v = inst.checker().check(open(cert).read().splitlines())
        assert v == ('WITNESS' if res['status'] == 1 else 'EMPTY'), v
        out['checked'] = round(time.time() - t0, 1)
    return out


if __name__ == '__main__':
    what, cap_s = sys.argv[1], float(sys.argv[2])
    rows = []
    if what == 'plants':
        rng = random.Random(cf.SEED + 11)
        books = {lang: cf.book(lang) for lang in ('EN', 'FI')}
        for c in d.cells(3):
            for lang in ('EN', 'FI'):
                same = rng.random() < 0.5
                inst, rejoin = sc.nine_plant(rng, c, lang, books[lang], same)
                r = run(inst, cap_s, 'dplant.cert')
                assert r['status'] != 0, ('EMPTY on a planted case', c.name, lang)
                r.update(cell=c.name, lang=lang, same_bits=same, glyphs_rejoin=rejoin)
                print(json.dumps(r), flush=True)
                rows.append(r)
    elif what == 'split':
        rng = random.Random(cf.SEED + 13)
        for c in d.cells(3):
            arms = cf.split_plant(rng, c)
            row = dict(cell=c.name)
            for a in ('E', 'W', 'A'):
                row[a] = run(arms[a], cap_s, 'dsplit.cert')
                if a in 'EW':
                    assert row[a]['status'] != 0, ('EMPTY on a possible arm', c.name, a)
            print(json.dumps(row), flush=True)
            rows.append(row)
    (GEN / f'dfs_controls_{what}.json').write_text(json.dumps(rows) + '\n')
