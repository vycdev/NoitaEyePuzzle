"""Offset counts and pair decisions. All offsets are physical occurrences."""
import time
from collections import Counter
from itertools import product
from shared import L, IDS, book, cell, digest, packets, save, split, traces, validate_deal
from constraints import bits, forward, forward_table, join, masks

CAP = 2000000


def count(x):
    return bin(x).count('1')


class Source:
    def __init__(self, text):
        self.text = text
        self.limit = len(text)-63
        assert self.limit > 0
        self.all = (1 << self.limit)-1
        data = [bytearray((len(text)+7)//8) for _ in range(30)]
        for i, j in enumerate(text):
            data[j][i//8] |= 1 << (i % 8)
        self.at = [int.from_bytes(b, 'little') for b in data]
        self.words = self.all & ((self.at[29] << 1) | 1)
        assert count(self.words) == 1+text[:self.limit-1].count(29)

    def supports(self, c, M):
        masks_by_y = []
        for m in M:
            masks_by_y.append(sum(self.at[j] for j, v in enumerate(m) if v & ((1 << c.A)-1)))
        return masks_by_y

    def scan(self, c, y, M, good, levels):
        # Each bit represents a source start. Parallel AND is exact even
        # when multiple starts have identical 64-character continuations.
        mask = self.all
        curve = []
        survivors = {n: [] for n in levels}
        for t, v in enumerate(y[:64]):
            mask &= (good[v] >> t) if t else sum(self.at[j] for j, m in enumerate(M[v]) if m)
            curve.append([count(mask), count(mask & self.words)])
            if not mask:
                break
            if t+1 in levels:
                survivors[t+1] = list(bits(mask))
        return curve, survivors

    def replay(self, c, y, table, levels):
        # Independent serial scan. Count each start by its first failing
        # clock and derive prefix populations by reverse accumulation.
        possible = [bytes(any(r < c.A or t == 0 for r in table[j][v])
                          for j in range(c.A)) for t, v in enumerate(y[:64])]
        fails = [0]*65
        wfails = [0]*65
        survivors = {n: [] for n in levels}
        text = self.text
        cutoff = min(levels)
        for i in range(len(text)-64+1):
            t = 0
            while t < 64 and possible[t][text[i+t]]:
                t += 1
            fails[t] += 1
            if i == 0 or text[i-1] == 29:
                wfails[t] += 1
            if t >= cutoff:
                for n in levels:
                    if t >= n:
                        survivors[n].append(i)
        curve = []
        for n in range(1, 65):
            curve.append([sum(fails[n:]), sum(wfails[n:])])
            if not curve[-1][0]:
                break
        return curve, survivors


def physical(c, xs, ys, arm, witness, wires=None):
    r0, pi, k = witness
    assert sorted(pi) == list(range(c.A)) and 0 <= r0 <= c.A
    assert arm == 'F' or k == list(c.tape[:len(k)])
    assert all(0 <= v < c.A for v in k)
    for i, (x, y) in enumerate(zip(xs, ys)):
        assert L.emit_y(c, r0, pi, k, x) == list(y)
        if wires is not None:
            head = wires[i][:c.frame]
            assert L.encode_wire(c, head, r0, pi, k, x) == wires[i][:c.frame+len(x)]


def run_cell(c, src, ys, wires, timer, cap=CAP, observer=None):
    M, tab = masks(c), forward_table(c)
    for y, row in enumerate(M):
        for j, v in enumerate(row):
            assert list(bits(v)) == tab[j][y]
    stages = ([(22, 18)] if c.frame == 3 else []) + [(24, 20), (40, 40), (64, 64)]
    start = time.process_time()
    good = src.supports(c, M)
    levels = list(zip(*stages))
    scans = [src.scan(c, y, M, good, ns) for y, ns in zip(ys, levels)]
    timer[0] += time.process_time()-start
    start = time.process_time()
    replay = [src.replay(c, y, tab, ns) for y, ns in zip(ys, levels)]
    assert scans == replay
    timer[1] += time.process_time()-start

    def decide(xs, obs, arm, ws):
        start = time.process_time()
        w, reason = join(c, M, xs, obs, arm)
        timer[0] += time.process_time()-start
        start = time.process_time()
        z = forward(c, tab, xs, obs, arm)
        timer[1] += time.process_time()-start
        assert (w is None) == (z is None)
        if w is not None:
            for a in (w, z):
                physical(c, xs, obs, arm, a, ws)
        return reason

    out = {'prefixAW': [s[0] for s in scans]}
    for arm in 'SF':
        report = []
        budget = cap
        prev = None
        for ns in stages:
            single, hist = [], []
            for p, n in enumerate(ns):
                cand = scans[p][1][n]
                accepted, reasons = [], Counter()
                for off in cand:
                    x = src.text[off:off+n]
                    reason = decide([x], [ys[p][:n]], arm, [wires[p]])
                    reasons[reason] += 1
                    if reason == 'ok':
                        accepted.append(off)
                if arm == 'F':
                    assert accepted == cand
                single.append(set(accepted))
                hist.append(reasons)
            def word(i):
                return i == 0 or src.text[i-1] == 29
            def both(pairs):
                return [len(pairs), sum(word(i) and word(j) for i, j in pairs)]
            # The length-40 and -64 decisions can only extend shorter hits.
            if prev is None:
                pool = product(*single)
            else:
                pool = ((a,b) for a,b in prev if a in single[0] and b in single[1])
            row = dict(n=ns, singles=[[len(s), sum(map(word, s))] for s in single],
                       why_single=hist)
            resets = [{i: M[y[0]][src.text[i]] for i in s} for y, s in zip(ys, single)]
            hist, whist = Counter(), Counter()
            winners = []
            for a, b in pool:
                if not resets[0][a] & resets[1][b]:
                    # Independently enumerate reset rows for index rejection.
                    assert not any(q[c.C[src.text[a]]] == ys[0][0] and q[c.C[src.text[b]]] == ys[1][0]
                                   for q in c.Q)
                    reason = 'reset'
                else:
                    if budget == 0:
                        raise RuntimeError('UNKNOWN: join cap')
                    budget -= 1
                    xs = [src.text[i:i+n] for i, n in zip((a, b), ns)]
                    obs = [y[:n] for y, n in zip(ys, ns)]
                    reason = decide(xs, obs, arm, wires)
                    if reason == 'ok':
                        winners.append((a, b))
                hist[reason] += 1
                if word(a) and word(b):
                    whist[reason] += 1
            row.update(why_pair=[hist, whist], pairs=both(winners))
            if observer is not None:
                observer(arm, ns, winners)
            prev = winners
            report.append(row)
        out[arm] = report
    return out


if __name__ == '__main__':
    validate_deal()
    t0 = time.process_time()
    timer = [0., 0.]
    src = Source(book())
    rows, seen = [], set()
    for tag, wires, decks in packets():
        for cid in IDS:
            c = cell(cid, decks)
            ys, events = traces(c, wires)
            if tag == 'eyes':
                assert [e for e in events if e[1] > 1] == split[cid]['split_events']
            row = dict(tag=tag, cid=cid, events=events)
            if ys is not None:
                pair = [ys[p][:64] for p in (0, 6)]
                seen.add((c.Q, tuple(c.C), tuple(map(tuple, pair))))
                row.update(run_cell(c, src, pair, [wires[0], wires[6]], timer))
            rows.append(row)
            assert time.process_time()-t0 < 1500
        print(tag, timer, flush=True)
    save('screen', dict(length=len(src.text), all=src.limit, words=count(src.words),
                        source_sha256=digest(src.text), distinct_table_traces=len(seen),
                        cpu=time.process_time()-t0, timers=timer, rows=rows))
