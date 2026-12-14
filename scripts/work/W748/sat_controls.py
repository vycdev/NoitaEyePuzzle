"""SAT-side controls: tiny brute force on both encodings and solvers (with checked proofs), nine-panel
bilingual plants (must be SAT and re-encrypt) and split-tail plants (E/W SAT, A expected UNSAT)."""
import json
import random
import subprocess
import sys
import time

import w748data as d
from w748lib import Instance, GEN, HERE
import controls_tiny as ct
import controls_full as cf
import satrun
from check import replay_witness

RUP = HERE / 'rupcheck.exe'


def rup(proof_path):
    out = subprocess.run([str(RUP), proof_path + '.cnf', proof_path], capture_output=True, text=True)
    return out.stdout.strip()


def tiny(n):
    rng = random.Random(ct.SEED + 7)
    stats = dict(decisions=0, agree=0, sat=0, unsat=0, proofs_verified=0, incompatible=0)
    for i in range(n):
        kind = ['plant', 'twokeys', 'noise', 'split'][i % 4]
        arms = ct.make(rng, kind)
        truth = {}
        for a, inst in arms.items():
            exact = inst.brute()
            truth[a] = exact
            for enc, solver in (('A', 'cadical195'), ('B', 'glucose4')):
                pp = str(GEN / f'tiny_{enc}.drup')
                r = satrun.solve(inst, enc, solver, 60, pp)
                assert r['status'] in ('SAT', 'UNSAT'), r
                assert (r['status'] == 'SAT') == exact, (i, a, enc, r, exact)
                if exact:
                    replay_witness(inst.phys, inst.wires, inst.copies, r['bits'], inst.cap)
                else:
                    v = rup(pp)
                    assert v.startswith('VERIFIED'), v
                    stats['proofs_verified'] += 1
                stats['decisions'] += 1
                stats['agree'] += 1
            stats['sat' if exact else 'unsat'] += 1
        if truth['E'] and truth['W'] and not truth['A']:
            stats['incompatible'] += 1
    return stats


def nine_plant(rng, cell, lang, text, same_bits):
    s = cell.start
    syms = cf.symbols(text, lang)
    lens = [99, 103, 118, 102, 137, 124, 119, 120, 114]

    def excerpt(n):
        o = rng.randrange(len(syms) - 500)
        return syms[o:o + n]
    ranks = rng.sample(range(82), 37)
    key = {x: (ranks[x], rng.randrange(2)) for x in range(37)}
    E1 = excerpt(lens[0] - s)
    W1 = E1[:50 - s] + excerpt(lens[1] - 50)
    for k in (*range(25, 29), *range(33, 37)):
        t = k - s
        want = key[E1[t]][1] if same_bits else 1 - key[E1[t]][1]
        W1[t] = rng.choice([x for x in range(37) if x != E1[t] and key[x][1] == want])
    share = lambda base, k, n: base[:k - s + 1] + excerpt(n - s - (k - s + 1))
    E2 = share(E1, 24, lens[2])
    W2 = share(E1, 2, lens[3])
    E3 = share(E1, 2, lens[4])
    W3 = share(E1, 2, lens[5])
    E4 = share(E3, 9, lens[6])
    W4 = share(E4, 20, lens[7])
    E5 = share(E4, 20, lens[8])
    texts = [E1, W1, E2, W2, E3, W3, E4, W4, E5]
    raw = d.deal(d.STOPS[cell.stop])[1]
    base = Instance(cell.B, raw, cell.direction, cell.previous(), 3, [[], []], [], 37)
    wires = [base.phys.encode([key[x] for x in tx]) for tx in texts]
    copies = [(0, 1, k - s) for k in d.COPY]
    rejoin = all(wires[0][k - s] == wires[1][k - s] for k in d.COPY)
    return Instance(cell.B, raw, cell.direction, cell.previous(), 3, wires, copies, 37), rejoin


def plants(seconds):
    rng = random.Random(cf.SEED + 11)
    books = {lang: cf.book(lang) for lang in ('EN', 'FI')}
    rows = []
    for c in d.cells(3):
        for lang in ('EN', 'FI'):
            same = rng.random() < 0.5
            inst, rejoin = nine_plant(rng, c, lang, books[lang], same)
            r = satrun.solve(inst, 'A', 'cadical195', seconds)
            row = dict(cell=c.name, lang=lang, same_bits=same, glyphs_rejoin=rejoin, status=r['status'],
                       wall=r['wall'], cpu=r.get('cpu'))
            if r['status'] == 'SAT':
                _, used = replay_witness(inst.phys, inst.wires, inst.copies, r['bits'], 37)
                row['used'] = used
            print(json.dumps(row), flush=True)
            rows.append(row)
    return rows


def split(seconds):
    rng = random.Random(cf.SEED + 13)
    rows = []
    for c in d.cells(3):
        arms = cf.split_plant(rng, c)
        row = dict(cell=c.name)
        for a in ('E', 'W', 'A'):
            pp = str(GEN / f'split_{a}.drup')
            r = satrun.solve(arms[a], 'A', 'cadical195', seconds, pp if a == 'A' else None)
            row[a] = r['status']
            if r['status'] == 'SAT':
                replay_witness(arms[a].phys, arms[a].wires, arms[a].copies, r['bits'], 37)
            if r['status'] == 'UNSAT':
                row[a + '_proof'] = rup(pp)
        print(json.dumps(row), flush=True)
        rows.append(row)
    return rows


if __name__ == '__main__':
    what = sys.argv[1]
    t0 = time.time()
    if what == 'tiny':
        out = tiny(int(sys.argv[2]))
        print(json.dumps(out))
    elif what == 'plants':
        out = plants(float(sys.argv[2]))
    elif what == 'split':
        out = split(float(sys.argv[2]))
    (GEN / f'sat_controls_{what}.json').write_text(json.dumps(dict(result=out, seconds=time.time() - t0)) + '\n')
