"""W758 controls (no Eye data): tiny exhaustive decisions and planted bilingual packets."""
import json
import random
import subprocess
import sys
import time
from itertools import product
from w758lib import *
from driver import packet, run, HERE, exe

RNG = random.Random(758)
SCAN, CHECK = exe('scan'), exe('check')


def set_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in set_partitions(rest):
        for i in range(len(part)):
            yield part[:i] + [[first] + part[i]] + part[i + 1:]
        yield [[first]] + part


def forward_ok(B, s0, law, pans, pool_of):
    for bar, gl in pans:
        s = s0
        for x in gl:
            g, s = encode_request(B, s, pool_of[x], bar, law)
            if g != x:
                return False
            bar = x
    return True


def tiny():
    stats = dict(cases=0, feasible=0, infeasible=0, agree=0, ov_sound=0, ov_cert=0, barred_retry=0, last_card=0)
    cases = []
    for N in (4, 5, 6):
        parts = list(set_partitions(list(range(N))))
        for rep in range(60):
            B = list(range(N)); RNG.shuffle(B)
            s0 = RNG.randrange(1, P)
            law = RNG.choice('RF')
            k = RNG.randrange(2, N + 1)
            npan = RNG.randrange(1, 4)
            if rep % 2 == 0:  # encoded from a hidden partition with <= k pools
                part = RNG.choice([q for q in parts if len(q) <= k])
                pool_of = {}
                for blk in part:
                    for c in blk:
                        pool_of[c] = set(blk)
                pans, okp = [], True
                opening = [RNG.choice(part) for _ in range(RNG.randrange(0, 3))]
                for _ in range(npan):
                    bar = RNG.choice([-1] + list(range(N)))
                    reqs = opening + [RNG.choice(part) for _ in range(RNG.randrange(2, 7))]
                    s, b, gl = s0, bar, []
                    for q in reqs:
                        if b in q and len(q) > 1:
                            stats['barred_retry'] += 1
                        g, s = encode_request(B, s, set(q), b, law)
                        if g is None:
                            okp = False
                            break
                        gl.append(g); b = g
                    if not okp:
                        break
                    pans.append((bar, gl))
                if not okp:
                    continue
            else:  # arbitrary no-double sequences
                pans = []
                for _ in range(npan):
                    bar = RNG.choice([-1] + list(range(N)))
                    gl, b = [], bar
                    for _ in range(RNG.randrange(2, 7)):
                        x = RNG.choice([c for c in range(N) if c != b]); gl.append(x); b = x
                    pans.append((bar, gl))
            # last-card hits
            for bar, gl in pans:
                s = s0
                for x in gl:
                    s2, sk = event(B, s, x, law)
                    if len(sk) == N - 1:
                        stats['last_card'] += 1
                    s = s2
            brute = False
            for q in parts:
                if len(q) > k:
                    continue
                pool_of = {c: set(blk) for blk in q for c in blk}
                if forward_ok(B, s0, law, pans, pool_of):
                    brute = True
                    break
            # overlap brute force for small N, k<=3: every event needs some pool among k subsets that emits it
            ov_brute = None
            if N <= 5 and k <= 3:
                subsets = [frozenset(c for c in range(N) if m >> c & 1) for m in range(1, 1 << N)]
                evs = []
                for bar, gl in pans:
                    s = s0
                    for x in gl:
                        evs.append((s, bar, x))
                        s, _ = event(B, s, x, law)
                        bar = x
                works = [{i for i, Q in enumerate(subsets) if encode_request(B, s, Q, bar, law)[0] == x} for s, bar, x in evs]
                ov_brute = False
                for tup in product(range(len(subsets)), repeat=k):
                    st = set(tup)
                    if all(w & st for w in works):
                        ov_brute = True
                        break
            cases.append((N, B, s0, law, k, pans, brute, ov_brute))
    for N, B, s0, law, k, pans, brute, ov_brute in cases:
        res = run(SCAN, packet(N, [k], 2000000, pans, [(B, s0, law, 0, 1)]), 1)[0]
        dec = res['res'][0] == 'Y'
        assert res['res'][0] in 'YNn', res
        stats['cases'] += 1
        stats['feasible' if brute else 'infeasible'] += 1
        stats['agree'] += dec == brute
        if ov_brute is not None:
            stats['ov_cert'] += res['ov'] > k
            stats['ov_sound'] += not (res['ov'] > k and ov_brute)
            stats['ov_checked'] = stats.get('ov_checked', 0) + 1
    assert stats['agree'] == stats['cases'], stats
    assert stats.get('ov_sound') == stats.get('ov_checked'), stats
    return stats


def random_partition(A):
    labels = list(range(83)); RNG.shuffle(labels)
    pools = [[labels[i]] for i in range(A)]
    for c in labels[A:]:
        RNG.choice(pools).append(c)
    return pools


def plant(lang, overlap=False):
    text, alpha = book(lang)
    A = len(alpha)
    stop = RNG.choice([9, 82, 83]); law = RNG.choice('RF'); frame = RNG.choice([1, 3])
    delay = RNG.randrange(0, 65536)
    B, s = deal()[stop]
    s0 = advance(s, delay)
    while True:
        if overlap:
            pools = [set(RNG.sample(range(83), RNG.randrange(2, 6))) for _ in range(A)]
        else:
            pools = [set(p) for p in random_partition(A)]
        pool = {ch: pools[i] for i, ch in enumerate(alpha)}
        # nine panels: group of 3 sharing a 24-letter opening, group of 3 sharing 20, three separate
        starts = [RNG.randrange(0, len(text) - 400) for _ in range(9)]
        base1, base2 = text[starts[0]:starts[0] + 24], text[starts[6]:starts[6] + 20]
        plains = []
        for i in range(9):
            L = RNG.randrange(95, 135)
            own = text[starts[i] + 30:starts[i] + 30 + L]
            plains.append((base1 + own)[:L] if i < 3 else (base2 + own)[:L] if i >= 6 else own)
        pans, ok = [], True
        for pt in plains:
            bar = -1 if frame == 1 else 5
            b, st, gl = bar, s0, []
            for ch in pt:
                g, st = encode_request(B, st, pool[ch], b, law)
                if g is None:
                    ok = False
                    break
                gl.append(g); b = g
            if not ok:
                break
            pans.append((bar, gl))
        if ok:
            break
    return dict(lang=lang, A=A, stop=stop, law=law, frame=frame, delay=delay, B=B, s=s, pans=pans, overlap=overlap)


def plants():
    stats = dict(packets=0, true_yes_A=0, true_yes_37=0, true_clique_le_A=0, ov_le_A=0, wrong_tested=0, wrong_rejected=0,
                 ov_packets=0, ov_true_le_A=0, check_agree=0, check_total=0, fork_unequal=0)
    for i in range(24):
        pk = plant('EN' if i % 2 == 0 else 'FI', overlap=False)
        A = pk['A']
        dl = deal()
        blocks = [(pk['B'], pk['s'], pk['law'], pk['delay'], pk['delay'] + 1)]
        wrong = [(pk['B'], pk['s'], pk['law'], (pk['delay'] + 1) % 65536, (pk['delay'] + 1) % 65536 + 1),
                 (pk['B'], pk['s'], 'F' if pk['law'] == 'R' else 'R', pk['delay'], pk['delay'] + 1)]
        other = 9 if pk['stop'] != 9 else 82
        wrong.append((dl[other][0], dl[other][1], pk['law'], pk['delay'], pk['delay'] + 1))
        text = packet(83, [A, 37], 2000000, pk['pans'], blocks + wrong)
        res = run(SCAN, text, 2)
        t = res[0]
        stats['packets'] += 1
        stats['true_yes_A'] += t['res'][0] == 'Y'
        stats['true_yes_37'] += t['res'][1] == 'Y'
        stats['true_clique_le_A'] += t['clique'] <= A
        stats['ov_le_A'] += t['ov'] <= A
        for kind, w in zip(('delay+1', 'other law', 'other stop'), res[1:]):
            stats['wrong_tested'] += 1
            stats['wrong_rejected'] += w['res'][1] in 'Nn'
            if w['res'][1] not in 'Nn':
                # check whether the wrong start merges with the true trajectory after the first request
                st_true = advance(pk['s'], pk['delay'])
                a, b, merge = st_true, advance(pk['s'], pk['delay'] + 1), None
                for n_, g0 in enumerate(pk['pans'][0][1]):
                    a = event(pk['B'], a, g0, pk['law'])[0]
                    b = event(pk['B'], b, g0, pk['law'])[0]
                    if a == b:
                        merge = n_ + 1
                        break
                stats.setdefault('wrong_accepted', []).append(dict(kind=kind, lang=pk['lang'], clique=w['clique'], merged_after_requests=merge))
        # forks: E1/W1 consumption after their shared opening differs
        a, b = pk['pans'][0][1], pk['pans'][1][1]
        stats['fork_unequal'] += a[24:30] != b[24:30]
        open(WORK / 'tmp_ctl_pk.txt', 'w').write(text)
        run(SCAN, text, 2, WORK / 'tmp_ctl_out.txt')
        r = subprocess.run([str(CHECK), str(WORK / 'tmp_ctl_out.txt')], input=text, capture_output=True, text=True)
        f = r.stdout.split()
        vals = dict(zip(f[0::2], map(int, f[1::2])))
        stats['check_total'] += vals['settings']
        stats['check_agree'] += min(vals['gfp_ok'], vals['ofp_ok'], vals['clique_ok'], vals['ov_ok'])
    for i in range(12):
        pk = plant('EN' if i % 2 == 0 else 'FI', overlap=True)
        A = pk['A']
        res = run(SCAN, packet(83, [A, 37], 200000, pk['pans'], [(pk['B'], pk['s'], pk['law'], pk['delay'], pk['delay'] + 1)]), 2)
        stats['ov_packets'] += 1
        stats['ov_true_le_A'] += res[0]['ov'] <= A
    assert stats['true_yes_A'] == stats['packets'] == stats['true_yes_37'] == stats['true_clique_le_A'] == stats['ov_le_A']
    assert stats['ov_true_le_A'] == stats['ov_packets']
    assert stats['check_agree'] == stats['check_total']
    return stats


if __name__ == '__main__':
    t = time.time()
    out = dict(tiny=tiny())
    print(out, flush=True)
    out['plants'] = plants()
    out['seconds'] = round(time.time() - t, 1)
    print(out)
    (OUT / 'controls.json').write_text(json.dumps(out, indent=1) + '\n')
