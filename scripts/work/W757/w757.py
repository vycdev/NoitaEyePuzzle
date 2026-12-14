"""W757 driver. Run from the repository (or mini) root:
  python -I scripts/work/W757/traces.py
  python -I scripts/work/W757/w757.py controls | named | forward | reverse | compare
Two Park-Miller draws per event (x_2t, x_2t+1 after the reset state), free selector."""
import hashlib, itertools, json, os, random, subprocess, sys, time, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT)
OUT = Path('results/work/W757'); GEN = Path('generated/work_W757')
EXE = GEN/('two.exe' if os.name == 'nt' else 'two')
P, G, S = 2147483647, 16807, 234899046
WIDTHS = (27, 30, 37)
CAP = 2_000_000
PREFIX_CAP = 2_000  # prefix-length diagnostic only: a capped prefix counts as not proven rejected
STAGES = ['regions', 'bins', 'members', 'capacity', 'cover_exhausted', 'SURVIVOR', 'CAPPED']
LENS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def save(name, obj):
    (OUT/name).write_text(json.dumps(obj, indent=1, sort_keys=True)+'\n')


def traces():
    return json.loads((GEN/'traces.json').read_text())


def run(mode, text, timeout=None):
    r = subprocess.run([str(EXE), mode], input=text, text=True, capture_output=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f'{mode} rc={r.returncode} {r.stderr[-2000:]}')
    return r.stdout


# ------------------------------------------------------------------ independent scalar oracle
def ordinal(s, m, mode, p=P):  # W732's form; equal to C++ floor(((m-1)s+(p-1)/2)/p) for odd p
    return (2*s*(m-1)+p)//(2*p) if mode else s*m//p


def draws(sigma, n, p=P, g=G):  # pre-advance state sigma -> draws x_0..x_{n-1}
    out, s = [], sigma
    for _ in range(n):
        s = s*g % p
        out.append(s)
    return out


def rows_for(clocks, x, maxclock=None):
    return [[(x[2*t], x[2*t+1]) for t in ts if maxclock is None or t < maxclock] for ts in clocks]


def forced0(pairs, p):
    r2 = lambda s: ordinal(s, 2, 1, p)
    r3 = lambda s: ordinal(s, 3, 1, p)
    okL = all(r2(a) == 0 or r2(b) == 0 for a, b in pairs)
    okU = all(r2(a) == 1 or r2(b) == 1 for a, b in pairs)
    okM = all(r3(a) == 1 or r3(b) == 1 for a, b in pairs)
    return not (okL or okU or okM)


def eligible(rows, m, mode, p):
    out = []
    for r in rows:
        if not r:
            out.append(None)  # unseen: universal
            continue
        e = {ordinal(r[0][0], m, mode, p), ordinal(r[0][1], m, mode, p)}
        for a, b in r[1:]:
            e &= {ordinal(a, m, mode, p), ordinal(b, m, mode, p)}
        out.append(e)
    return out


def match(slots, E, n, banned=()):
    """slots: list of (m,k); E[m][y] set or None. Kuhn matching, slot -> distinct rank."""
    owner = {}
    def ok(y, s):
        e = E[s[0]][y]
        return e is None or s[1] in e
    def place(i, seen):
        for y in range(n):
            if y in seen or y in banned or not ok(y, slots[i]):
                continue
            seen.add(y)
            if y not in owner or place(owner[y], seen):
                owner[y] = i
                return True
        return False
    return all(place(i, set()) for i in range(len(slots)))


def decide_py(rows, A, mode, p=P, cap=CAP):
    n = len(rows); top = n-A+1
    q0 = sum(1 for r in rows if r and forced0(r, p))
    if q0 >= A:
        return (q0, None, None, None, 0)
    E = {m: eligible(rows, m, mode, p) for m in range(2, top+1)}
    q1 = sum(1 for y in range(n) if rows[y] and all(not E[m][y] for m in E))
    if q1 >= A:
        return (q0, q1, None, None, 1)
    K, members = {}, set()
    for m in E:
        k = 0
        while (k+1)*m <= n and match([(m, j) for j in range(m)]*(k+1), E, n):
            k += 1
        K[m] = k
        if k:
            for y in range(n):
                if y in members:
                    continue
                opts = range(m) if E[m][y] is None else E[m][y]
                for j in opts:
                    if match([(m, i) for i in range(m) if i != j], E, n, banned={y}):
                        members.add(y)
                        break
    capacity = sum((m-1)*K[m] for m in K)
    if len(members) < n-A+1:
        return (q0, q1, len(members), capacity, 2)
    if capacity < n-A:
        return (q0, q1, len(members), capacity, 3)
    # exact: largest sizes first (the C++ route goes smallest first)
    sizes = sorted((m for m in K if K[m]), reverse=True)
    count = [0]
    def rec(i, rem, chosen):
        if rem == 0:
            return True
        if i == len(sizes):
            return False
        m = sizes[i]
        hi = min(K[m], rem//(m-1))
        for c in range(hi, -1, -1):
            count[0] += 1
            if count[0] > cap:
                raise TimeoutError
            trial = chosen + [(m, j) for j in range(m)]*c
            if c and not match(trial, E, n):
                continue
            if rec(i+1, rem-c*(m-1), trial):
                return True
        return False
    try:
        ok = rec(0, n-A, [])
    except TimeoutError:
        return (q0, q1, len(members), capacity, 6)
    return (q0, q1, len(members), capacity, 5 if ok else 4)


def brute(rows, A, mode, p):
    """Every set partition into A blocks, every order inside each block."""
    n = len(rows)
    def blocks(i, cur):
        if i == n:
            if len(cur) == A:
                yield cur
            return
        for b in cur:
            b.append(i)
            yield from blocks(i+1, cur)
            b.pop()
        if len(cur) < A:
            cur.append([i])
            yield from blocks(i+1, cur)
            cur.pop()
    def fits(block):
        m = len(block)
        if m == 1:
            return True
        for perm in itertools.permutations(block):
            if all(all(k in (ordinal(a, m, mode, p), ordinal(b, m, mode, p)) for a, b in rows[y])
                   for k, y in enumerate(perm)):
                return True
        return False
    return any(all(fits(b) for b in part) for part in blocks(0, []))


def probe(cases, cap=CAP):
    text = ''
    for rows, A, mode, p in cases:
        text += f'{p} {len(rows)} {A} {mode} {cap}\n'
        text += ' '.join(f'{len(r)} ' + ' '.join(f'{a} {b}' for a, b in r) for r in rows) + '\n'
    out = run('probe', text).splitlines()
    assert len(out) == len(cases)
    res = []
    for line in out:
        v = line.split()
        res.append((tuple(map(int, v[:6])), v[6:]))
    return res


def scan(clockmap, direction, p=P, g=G, first=None, limit=None, widths=WIDTHS, cap=CAP, timeout=None):
    n = len(next(iter(clockmap.values())))
    if first is None:
        first = S*G % P if direction == 'forward' else 1
    limit = limit or p-1
    text = f'{p} {g} {first} {limit} {n} {len(widths)} {len(clockmap)} {cap} ' + ' '.join(map(str, widths)) + '\n'
    for k, ts in clockmap.items():
        text += k + ' ' + ' '.join(f'{len(r)} ' + ' '.join(map(str, r)) for r in ts) + '\n'
    t0 = time.monotonic()
    head, *lines = run(direction, text, timeout).splitlines()
    wall = time.monotonic()-t0
    size, total, squares, pages, cpu, seams, refined = head.split()
    assert int(size) == limit
    if limit == p-1:
        assert int(total) == p*(p-1)//2
        assert int(squares) == (p-1)*p*(2*p-1)//6 % 2**64
    ans, notes = {}, []
    for line in lines:
        if line.startswith('# '):
            notes.append(line[2:])
            continue
        k, *rest = line.split()
        v = list(map(int, rest))
        h, st = v[:n+1], v[n+1:]
        assert sum(h) == limit and len(st) == 2*len(widths)*7
        stages = {}
        for i, (mode, a) in enumerate((m, a) for m in 'FR' for a in widths):
            row = st[7*i:7*i+7]
            assert sum(row) == limit and row[0] >= sum(h[a:])
            stages[mode+str(a)] = dict(zip(STAGES, row))
        ans[k] = dict(minimum=next(i for i, c in enumerate(h) if c), histogram=h, stages=stages)
    return dict(direction=direction, first=first, covered=limit, pages=int(pages), cpu=float(cpu), wall=wall,
                seam_checks=int(seams), refined_phase_traces=int(refined), traces=ans, notes=notes)


# ------------------------------------------------------------------ controls
def primitive_root(p):
    fac = [q for q in range(2, p) if (p-1) % q == 0 and all(q % r for r in range(2, q))]
    return next(g for g in range(2, p) if all(pow(g, (p-1)//q, p) != 1 for q in fac))


def bin_lemma(p, mmax=83):
    h = (p-1)//2
    checked = 0
    for mode in (0, 1):
        for m in range(2, mmax+1):
            if mode == 1 and m == 1:
                continue
            for k in range(m):
                if mode == 0:
                    lo, hi = -(-k*p//m), -(-(k+1)*p//m)-1
                else:
                    lo, hi = -(-(k*p-h)//(m-1)), -(-((k+1)*p-h)//(m-1))-1
                lo, hi = max(lo, 1), min(hi, p-1)
                if lo > hi:
                    continue
                assert ordinal(lo, m, mode, p) == k == ordinal(hi, m, mode, p)
                assert lo == 1 or ordinal(lo-1, m, mode, p) != k
                assert hi == p-1 or ordinal(hi+1, m, mode, p) != k
                inL, inU = 2*hi < p, 2*lo > p
                inM = 4*lo > p and 4*hi < 3*p
                assert inL or inU or inM, (p, m, k, mode, lo, hi)
                checked += 1
    return checked


def tiny_controls(rng):
    out = dict(cycles={}, decisions=0, feasible=0, stage_counts=[0]*7)
    for p in (11, 13, 31, 61, 67, 101, 127, 257):
        g = primitive_root(p)
        assert bin_lemma(p, 8) > 0
        for trial in range(3):
            n = rng.randint(5, 7)
            # packet from a planted book half the time, random ranks otherwise
            panels = rng.randint(2, 3)
            L = rng.randint(4, 9)
            if trial == 0:
                pk = [[rng.randrange(n) for _ in range(L)] for _ in range(panels)]
            else:
                A0 = rng.randint(2, n-1)
                cut = sorted(rng.sample(range(1, n), A0-1))
                perm = list(range(n)); rng.shuffle(perm)
                pools = [perm[a:b] for a, b in zip([0]+cut, cut+[n])]
                sig = rng.randrange(1, p)
                x = draws(sig, 2*L, p, g)
                mode = rng.randint(0, 1)
                pk = []
                for _ in range(panels):
                    row = []
                    for t in range(L):
                        pl = rng.choice(pools); m = len(pl)
                        row.append(pl[ordinal(x[2*t+rng.randint(0, 1)], m, mode, p)])
                    pk.append(row)
            seen = set(itertools.chain(*pk))
            if len(seen) < n:  # relabel to make every rank seen
                lab = {y: i for i, y in enumerate(sorted(seen))}
                pk = [[lab[y] for y in r] for r in pk]
                n = len(seen)
            if n < 3:
                continue
            ts = [sorted({t for r in pk for t, y in enumerate(r) if y == v}) for v in range(n)]
            widths = tuple(a for a in (2, 3, 4) if a < n)
            res = {}
            for direction in ('forward', 'reverse'):
                first = g if direction == 'forward' else 1
                r = scan({'t': ts}, direction, p, g, first, p-1, widths)
                res[direction] = r['traces']['t']
            assert res['forward'] == res['reverse']
            # scalar per-phase oracle
            hist = [0]*(n+1)
            stages = {mm+str(a): [0]*7 for mm in 'FR' for a in widths}
            cases = []
            for x0 in range(1, p):
                x = [x0*pow(g, j, p) % p for j in range(2*max(map(max, ts))+2)]
                rows = rows_for(ts, x)
                q = sum(1 for rr in rows if rr and forced0(rr, p))
                hist[q] += 1
                for mode in (0, 1):
                    for a in widths:
                        cases.append((rows, a, mode, p))
            got = probe(cases)
            for (rows, a, mode, pp), (v, cover) in zip(cases, got):
                py = decide_py(rows, a, mode, pp)
                assert v[0] == py[0] and v[4] == py[4], (v, py)
                if py[1] is not None:
                    assert v[1] == py[1]
                if py[2] is not None:
                    assert v[2] == py[2] and v[3] == py[3]
                bf = brute(rows, a, mode, pp)
                assert bf == (v[4] == 5), (p, rows, a, mode, v, bf)
                stages['FR'[mode]+str(a)][v[4]] += 1
                out['decisions'] += 1
                out['feasible'] += bf
                out['stage_counts'][v[4]] += 1
            assert hist == res['forward']['histogram'], (hist, res['forward']['histogram'])
            for key, row in stages.items():
                assert row == [res['forward']['stages'][key][s] for s in STAGES], (key, row)
            out['cycles'][f'{p}/{trial}'] = dict(n=n, g=g, phases=p-1, widths=widths)
    return out


def kalevala(lang):
    path = 'data/reference_texts/kalevala_english_pg5186.txt' if lang == 'EN' else 'data/reference_texts/kalevala_finnish_pg7000.txt'
    t = unicodedata.normalize('NFC', Path(path).read_text(encoding='utf-8')).upper()
    ok = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if lang == 'FI' else ''))
    s = ''.join(c if c in ok else ' ' for c in t)
    s = ' '.join(s.split())
    alpha = sorted(ok) + [' ']
    return s, alpha


def plant(rng, lang, A, mode, sigma):
    text, alpha = kalevala(lang)
    alpha = alpha + [f'#{i}' for i in range(A-len(alpha))]  # unused extra letters
    assert len(alpha) == A
    freq = {c: text.count(c) for c in alpha}
    # pool sizes: one each, rest by weighted frequency; random member order
    sizes = {c: 1 for c in alpha}
    for _ in range(82-A):
        c = rng.choices(alpha, weights=[freq[c]+1 for c in alpha])[0]
        sizes[c] += 1
    ranks = list(range(82)); rng.shuffle(ranks)
    pools, i = {}, 0
    for c in alpha:
        pools[c] = ranks[i:i+sizes[c]]; i += sizes[c]
    starts = [rng.randrange(0, len(text)-200) for _ in range(9)]
    msgs = [list(text[s:s+L]) for s, L in zip(starts, LENS)]
    for group, k in [((0, 1, 2), 23), ((6, 7, 8), 19), ((4, 6, 7, 8), 8), (range(3, 9), 4), (range(9), 1)]:
        g0 = min(group)
        for j in group:
            msgs[j][:k] = msgs[g0][:k]
    x = draws(sigma, 2*max(LENS)+2)
    pk, opposite = [], 0
    for i, msg in enumerate(msgs):
        row, h = [], 0
        for t, c in enumerate(msg):
            pick = h & 1
            if t == 7 and i == 1:  # panel 1 takes the other draw than panel 0 at shared clock 7
                pick = 1 - pick
            pl = pools[c]; m = len(pl)
            row.append(pl[ordinal(x[2*t+pick], m, mode, P)])
            h = h*31 + alpha.index(c) + 7
        pk.append(row)
    a0 = [pools[msgs[0][7]][ordinal(x[14+j], len(pools[msgs[0][7]]), mode, P)] for j in (0, 1)]
    opposite = int(a0[0] != a0[1] and pk[0][7] != pk[1][7])
    free = [[rng.choice(pools[c]) for c in msg] for msg in msgs]
    return pk, free, opposite, None


def clocks_of(pk, n=82):
    ts = [set() for _ in range(n)]
    for row in pk:
        for t, y in enumerate(row):
            ts[y].add(t)
    return [sorted(s) for s in ts]


def plant_controls(rng):
    res = []
    for lang, A in (('EN', 27), ('FI', 30), ('EN', 37), ('FI', 37)):
        for mode in (1, 0):
            sigma = rng.randrange(1, P)
            pk, free, opp, unusedletters = plant(rng, lang, A, mode, sigma)
            ts = clocks_of(pk)
            x = draws(sigma, 2*max(LENS)+2)
            (v, cover), = probe([(rows_for(ts, x), A, mode, P)])
            py = decide_py(rows_for(ts, x), A, mode)
            assert v[4] == 5 == py[4], (lang, A, mode, v, py)
            # packed window around the hidden phase, both directions
            x0 = x[0]; r = rng.randrange(1000, 60000)
            win = {}
            for direction in ('forward', 'reverse'):
                if direction == 'forward':
                    first = x0*pow(G, P-1-r, P) % P
                else:
                    first = x0*pow(G, 131071-r, P) % P  # reverse goes down from first; same phase set
                out = scan({'plant': ts}, direction, first=first, limit=131072, widths=(A,))
                hits = [nl for nl in out['notes'] if nl.split()[1] == str(x0) and nl.split()[2] == 'FR'[mode]+str(A)]
                assert hits and 'stage5' in hits[0], (direction, out['notes'][:5])
                st = out['traces']['plant']['stages']['FR'[mode]+str(A)]
                win[direction] = dict(survivors=st['SURVIVOR'], capped=st['CAPPED'],
                                      q0_min=out['traces']['plant']['minimum'], hist=out['traces']['plant']['histogram'])
            assert win['forward'] == win['reverse']
            # negatives: shifted phases and free homophones (no generator)
            neg = []
            for shift in (1, -1):
                y0 = x0*pow(G, shift % (P-1), P) % P
                xs = [y0*pow(G, j, P) % P for j in range(2*max(LENS)+2)]
                neg.append(probe([(rows_for(ts, xs), A, mode, P)])[0][0][4])
            tf = clocks_of(free)
            neg.append(probe([(rows_for(tf, x), A, mode, P)])[0][0][4])
            res.append(dict(lang=lang, A=A, sampler='FR'[mode], hidden_state=sigma, opposite_choice=opp,
                            unseen_ranks=sum(1 for t in ts if not t), true_phase=list(v), window=win['forward'],
                            negatives_stage=neg))
            print(res[-1], flush=True)
    return res


def controls():
    rng = random.Random(757)
    t0 = time.monotonic()
    lemma = bin_lemma(P)
    tiny = tiny_controls(rng)
    print('tiny', tiny['decisions'], tiny['feasible'], tiny['stage_counts'], flush=True)
    plants = plant_controls(rng)
    save('controls.json', dict(bin_lemma_bins=lemma, tiny=tiny, plants=plants, seconds=time.monotonic()-t0))


# ------------------------------------------------------------------ eyes
def named():
    tr = traces(); ans = {}
    for key, v in tr.items():
        ts = v['clocks']
        for sigma in v['stops']:
            x = draws(sigma, 2*136+2)
            assert x[0] == sigma*G % P and x[5] == sigma*pow(G, 6, P) % P
            cases = [(rows_for(ts, x), a, mode, P) for mode in (0, 1) for a in WIDTHS]
            got = probe(cases)
            rows = {}
            for (rr, a, mode, _), (vv, cover) in zip(cases, got):
                py = decide_py(rr, a, mode)
                assert vv[0] == py[0] and vv[4] == py[4] and (py[1] is None or vv[1] == py[1])
                # shortest rejecting clock prefix (eligibility only shrinks as clocks are added)
                lo, hi = 0, 137
                if vv[4] in (5, 6):
                    first = None
                else:
                    while hi-lo > 1:
                        mid = (lo+hi)//2
                        (w, _), = probe([(rows_for(ts, x, mid), a, mode, P)], PREFIX_CAP)
                        if w[4] in (5, 6):
                            lo = mid
                        else:
                            hi = mid
                    first = hi
                    (w, _), = probe([(rows_for(ts, x, hi), a, mode, P)], PREFIX_CAP)
                    assert w[4] not in (5, 6)
                    (w, _), = probe([(rows_for(ts, x, hi-1), a, mode, P)], PREFIX_CAP)
                    assert w[4] in (5, 6)
                    first_stage = STAGES[probe([(rows_for(ts, x, hi), a, mode, P)], PREFIX_CAP)[0][0][4]]
                rows['FR'[mode]+str(a)] = dict(q0=vv[0], q1=vv[1], members=vv[2], capacity=vv[3],
                                               stage=STAGES[vv[4]], first_rejecting_clocks=first,
                                               stage_at_first=first_stage if first else None, cover=cover)
            ans[f'{key}@{sigma}'] = rows
            print(key, sigma, {k: (r['q0'], r['stage'], r['first_rejecting_clocks']) for k, r in rows.items()}, flush=True)
    save('named.json', ans)


def null_traces():
    """SD c1 traces of four random decks, Python Random(757+i) (only used if an Eye phase survives)."""
    msgs = [v for v in json.loads(Path('data/derived/messages.json').read_text())['messages'].values()]
    order = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
    allm = json.loads(Path('data/derived/messages.json').read_text())['messages']
    msgs = [allm[k]['values'] for k in order]
    out = {}
    for i in range(4):
        rng = random.Random(757+i)
        while True:
            B = list(range(83)); rng.shuffle(B)
            if B[0] != 66:
                break
        pk = []
        for m in msgs:
            ys = []
            for c in range(1, len(m)):
                prev = B[0] if c == 1 else m[c-1]
                ys.append([x for x in B if x != prev].index(m[c]))
            pk.append(ys)
        out[f'null{i}-SD-c1'] = clocks_of(pk)
    return out


def main():
    action = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    if action == 'controls':
        controls()
    elif action == 'named':
        named()
    elif action in ('forward', 'reverse'):
        tr = traces()
        r = scan({k: v['clocks'] for k, v in tr.items()}, action)
        save(action+'.json', r)
        print(action, r['cpu'], r['wall'], flush=True)
    elif action == 'nulls':
        r = scan(null_traces(), sys.argv[2])
        save('nulls_'+sys.argv[2]+'.json', r)
        print('nulls', r['cpu'], r['wall'], flush=True)
    elif action == 'compare':
        a, b = [json.loads((OUT/(k+'.json')).read_text()) for k in ('forward', 'reverse')]
        assert a['traces'] == b['traces'] and a['covered'] == b['covered'] == P-1
        assert sorted(a['notes']) == sorted(b['notes'])
        for k, r in a['traces'].items():
            print(k, r['minimum'], r['histogram'][r['minimum']], {s: {x: y for x, y in v.items() if y and x != 'regions'} for s, v in r['stages'].items()})
    else:
        raise ValueError(action)


if __name__ == '__main__':
    main()
