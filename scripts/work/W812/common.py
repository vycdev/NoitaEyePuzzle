"""Public W782 input adapter, with all outputs and temporary copies local to W812."""
from pathlib import Path
import json
import os
import sys
import types

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / 'generated/work_W812'
OUT = ROOT / 'results/work/W812'
for folder in (GEN, OUT):
    folder.mkdir(exist_ok=True, parents=True)
assert __debug__, 'run with checks enabled'
os.environ['W720_IN'] = str(GEN / 'in')
sys.path.insert(1, str(ROOT / 'scripts/work/W782'))
path = ROOT / 'scripts/work/W782/shared.py'
code = path.read_text().replace('work_W782', 'work_W812').replace('results/work/W782', 'results/work/W812').replace('(782,)', '(812,)')
# W782 runs FI30 only. Generalize its two split replay loops for the original EN27.
code = code.replace('range(30 + (not t))', 'range(c.A + (not t))').replace('r < 30 or not t', 'r < c.A or not t')
S = sys.modules['shared'] = types.ModuleType('shared')
S.__file__ = str(path)
exec(compile(code, str(path), 'exec'), S.__dict__)
assert S.OUT == OUT and S.L.GEN == GEN
import constraints as W
import screen
L, IDS, rng, save = S.L, S.IDS, S.rng, S.save
STAGES = [(24, 20), (40, 40), (64, 64)]


def source(text=None):
    text = S.book() if text is None else text
    src = screen.Source(text)
    starts = [i for i in range(len(text)-63) if i == 0 or text[i-1] == 29]
    assert len(starts) == screen.count(src.words)
    mask = src.words.to_bytes((src.limit+7)//8, 'little')
    assert all(mask[i//8] & (1 << (i % 8)) for i in starts)
    return text, starts


def checks():
    S.validate_deal()
    records = json.loads((ROOT / 'results/work/W756/split.json').read_text())
    w = L.eye_wires()
    stats = []
    for cid, rec in enumerate(records):
        c = L.Cell(cid)
        assert c.label() == rec['label'] and cid == rec['cid']
        ys, events = S.traces(c, w)
        split = [e for e in events if e[1] > 1]
        bad = next((i for i, e in enumerate(split) if e[-1] == 0), len(split))
        assert not any(e[2] == 0 and e[1] == 1 for e in events)
        assert (bad == len(split)) == rec['split_ok'] == (cid in IDS)
        assert split[:bad+1] == rec['split_events']
        fail = None
        if bad < len(split):
            t = split[bad][0]
            assert t == rec['fail_t']
            fail = t + c.frame
            groups = {}
            for name, y in zip(S.base.PANELS, ys):
                groups.setdefault(tuple(y[:t]), []).append((name, y[t]))
            assert any([n for n, _ in g] == rec['fail_panels'] and
                       len(set(v for _, v in g)) == split[bad][1] for g in groups.values())
        stats.append([cid, c.label(), fail, split])
    assert len(records) == 48
    return stats


def perm(g, n):
    p = list(range(n))
    g.shuffle(p)
    return p


def wire(c, x, r0, pi, sigma, k, head):
    return L.encode_wire(c, head, r0, [pi[sigma.index(j)] for j in range(c.A)], k,
                         [sigma[j] for j in x])


def physical(c, xs, ys, wires, w):
    # Check via W782 applied on renamed letters and directly in original names.
    sigma, (r0, u, k) = w
    n = c.A
    assert sorted(sigma) == list(range(n)) and sorted(u) == list(range(n))
    assert len(k) == max(map(len, xs)) and 0 <= r0 <= n
    zs = [[sigma[j] for j in x] for x in xs]
    screen.physical(c, zs, ys, 'F', (r0, u, k), wires)
    pi = [u[j] for j in sigma]
    for i, (x, y) in enumerate(zip(xs, ys)):
        seq = []
        for t, j in enumerate(x):
            r = (pi[x[t-1]] + k[t]) % n if t else r0
            seq.append(c.Q[r][c.C[sigma[j]]])
        assert seq == list(y)
        if wires:
            assert S.sd.enc_sd(c.B, seq, c.frame, wires[i][:c.frame]) == wires[i][:c.frame+len(x)]
