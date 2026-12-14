"""Find the last equal-length joint prefix without dropping repeated offsets."""
from collections import Counter
import json
import re
import time
from constraints import bits, masks, forward_table, join, forward
from screen import Source, physical, CAP
from shared import OUT, IDS, L, base, book, cell, packets, rng, save, traces, validate_deal


def groups(c, src, y, tab, M, good, n, words):
    # Independently replay the underlying offset index using a look-ahead
    # (a consuming match would skip overlapping prefixes).
    si = src.words if words else src.all
    chars = []
    for t, v in enumerate(y[:n]):
        si &= good[v] >> t if t else sum(src.at[j] for j, b in enumerate(M[v]) if b)
        legal = bytes(j for j in range(c.A) if any(t == 0 or r < c.A for r in tab[j][v]))
        if not legal:
            assert not si
            return {}
        chars.append(b'[' + legal + b']')  # FI30 encoded by byte values 0..29
    pos = list(bits(si))
    direct = [m.start() for m in re.finditer(b'(?=' + b''.join(chars) + b')', src.text[:src.limit+n-1])
              if not words or m.start() == 0 or src.text[m.start()-1] == 29]
    assert pos == direct
    return Counter(src.text[i:i+n] for i in pos)


def last(c, src, Y, wires, curves):
    M, tab = masks(c), forward_table(c)
    good = src.supports(c, M)
    result = {}
    calls = Counter()
    for words in (False, True):
        # The previous 64-available support scans retain the zero frontier.
        depth = min(next((t for t, p in enumerate(a) if p[int(words)] == 0), 64) for a in curves)
        todo = set('SF')
        output = result['words' if words else 'all'] = {}
        for n in range(depth, 0, -1):
            ys = [y[:n] for y in Y]
            sets = [groups(c, src, y, tab, M, good, n, words) for y in ys]
            assert all(sum(s.values()) == a[n-1][int(words)] for s, a in zip(sets, curves))
            # The Cartesian product of the two lists for a reset row is exact.
            # Union over rows first so that compatible rows never multiply a pair.
            idx = [[[] for _ in range(31)] for _ in range(2)]
            for p, ss in enumerate(sets):
                for x in ss:
                    for r in bits(M[ys[p][0]][x[0]]):
                        idx[p][r].append(x)
            pairs = set()
            for a, b in zip(*idx):
                if len(a)*len(b) > CAP:
                    raise RuntimeError('UNKNOWN: index cap')
                pairs.update((x,z) for x in a for z in b)
                if len(pairs) > CAP:
                    raise RuntimeError('UNKNOWN: index cap')
            starts = [{x[0] for x in s} for s in sets]
            legal = {(x,z) for x in starts[0] for z in starts[1]
                     if any(q[c.C[x]] == ys[0][0] and q[c.C[z]] == ys[1][0] for q in c.Q)}
            assert all((x[0],z[0]) in legal for x,z in pairs)
            freq = [Counter(x[0] for x in s) for s in sets]
            assert len(pairs) == sum(freq[0][x]*freq[1][z] for x,z in legal)
            for arm in sorted(todo):
                calls[arm] += len(pairs)
                if calls[arm] > CAP:
                    raise RuntimeError('UNKNOWN: join cap')
                single = {}
                def alone(i,x):
                    if arm == 'F':
                        return True
                    if (i,x) not in single:
                        v, _ = join(c, M, [x], [ys[i]], arm)
                        z = forward(c, tab, [x], [ys[i]], arm)
                        assert (v is None) == (z is None)
                        single[i,x] = v is not None
                    return single[i,x]
                why, distinct = Counter(), Counter()
                separate = 0
                for x, z in pairs:
                    weight = sets[0][x]*sets[1][z]
                    if alone(0,x) and alone(1,z):
                        separate += weight
                    w, reason = join(c, M, [x,z], ys, arm)
                    v = forward(c, tab, [x,z], ys, arm)
                    assert (w is None) == (v is None)
                    if w is not None:
                        for witness in (w,v):
                            physical(c, [x,z], ys, arm, witness, wires)
                    why[reason] += weight
                    distinct[reason] += 1
                if why['ok']:
                    assert why['ok'] <= separate
                    output[arm] = dict(n=n, reset=sum(why.values()), separate=separate,
                                       count=why['ok'], distinct=distinct['ok'], why=why)
                    todo.remove(arm)
            if not todo:
                break
        for arm in todo:
            output[arm] = dict(n=0, reset=0, separate=0, count=0, distinct=0)
    result['indexed'] = dict(calls)
    return result


def controls():
    tested = 0
    for cid in IDS:
        c = cell(cid)
        r = rng('frontier',cid)
        a = bytes(r.choices(range(29), k=4))
        b = a if cid % 2 else bytes(r.choices(range(29), k=4))
        text = b'\x1d'.join([a,b,a]) + bytes(r.choices(range(29), k=62))
        src = Source(text)
        for arm in 'SF':
            pi = r.sample(range(30), 30)
            k = c.tape if arm == 'S' else r.choices(range(30), k=64)
            xs = [text[i:i+64] for i in (0,5)]
            wires = [L.encode_wire(c, [base.C0[p],66,5][:c.frame], 30, pi, k, x)
                     for p,x in zip((0,6), xs)]
            # Force a support failure later in the packet by aiming at a
            # rank with no producing row at this source letter.
            ys = [L.trace(c,z) for z in wires]
            M, tab = masks(c), forward_table(c)
            ys[0][4] = next(v for v in range(82) if M[v][text[4]] == 0)
            wires[0] = L.w721lib.enc_sd(c.B, ys[0], c.frame, wires[0][:c.frame])
            curves = [src.scan(c, y, M, src.supports(c,M), [4])[0] for y in ys]
            got = last(c, src, ys, wires, curves)
            for key in ('all','words'):
                allowed = [i for i in range(src.limit) if key=='all' or not i or text[i-1] == 29]
                for mode in 'SF':
                    ans = got[key][mode]
                    for n in range(max(1,ans['n']), 65):
                        # Directly visit every offset pair at the claimed
                        # frontier and at its immediate successor.
                        v = sum(forward(c, tab, [text[i:i+n],text[j:j+n]], [y[:n] for y in ys], mode)
                                is not None for i in allowed for j in allowed)
                        assert v == (ans['count'] if ans['n']==n else 0)
                        if not v:
                            break
                    if mode == arm:
                        assert ans['n'] >= 4
                    tested += 1
    return tested


if __name__ == '__main__':
    validate_deal()
    tested = controls()
    t0 = time.process_time()
    src = Source(book())
    prior = {(r['tag'],r['cid']):r for r in json.loads((OUT/'screen.json').read_text())['rows']}
    rows = []
    for tag,w,decks in packets():
        for cid in IDS:
            c = cell(cid,decks)
            ys, events = traces(c,w)
            before = prior[tag,cid]
            assert events == before['events']
            if ys is None:
                continue
            got = last(c,src,[ys[p][:64] for p in (0,6)], [w[0],w[6]], before['prefixAW'])
            rows.append(dict(tag=tag,cid=cid,**got))
            assert time.process_time()-t0 < 1500
        print(tag, time.process_time()-t0, flush=True)
    save('frontier',dict(cpu=time.process_time()-t0, controls=tested,rows=rows))
