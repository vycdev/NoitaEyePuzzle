"""W770 driver: k consecutive Park-Miller draws per event, free selector among them (W757 with k >= 3).
Run from the repository (or mini) root, after python -I scripts/work/W770/traces.py and
clang++ -O3 -march=native -std=c++17 scripts/work/W770/kdraw.cpp -o generated/work_W770/kdraw(.exe):
  python -I scripts/work/W770/w770.py controls        # lemma, tiny exhaustive oracles, plants per k, fork length
  python -I scripts/work/W770/w770.py named           # three matched stops, every k
  python -I scripts/work/W770/w770.py window eyes forward|reverse
  python -I scripts/work/W770/w770.py packets         # 8 relabelled + 8 random-deck packets on the chosen traces
  python -I scripts/work/W770/w770.py window nulls forward|reverse
  python -I scripts/work/W770/w770.py verify          # Python oracle + explicit pools for first fits
  python -I scripts/work/W770/w770.py summary
"""
import hashlib, itertools, json, os, random, statistics, subprocess, sys, time, unicodedata
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT)
OUT = Path('results/work/W770'); GEN = Path('generated/work_W770')
EXE = Path(os.environ.get('W770_EXE', GEN/('kdraw.exe' if os.name == 'nt' else 'kdraw')))
P, G, S = 2147483647, 16807, 234899046
WIDTHS = (27, 30, 37)
KS = (3, 4, 5, 6, 7, 8)
WINDOW = 512
CAP = 200_000
STAGES = ['regions', 'ends', 'bins', 'count', 'capacity', 'cover_exhausted', 'SURVIVOR', 'CAPPED']
LENS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CELLS = [(m, a) for m in 'FR' for a in WIDTHS]  # order of the C++ output: mode 0 = F, 1 = R


def save(name, obj):
    (OUT/name).write_text(json.dumps(obj, indent=1, sort_keys=True)+'\n')


def load(name):
    full = GEN/(name[:-5]+'.full.json')  # compacted receipts keep their full copy under generated/
    return json.loads((full if full.exists() else OUT/name).read_text())


def compact():
    """Replace per-fit note lists in window/orbit receipts by count + sha256 (full copies stay in generated/)."""
    for path in sorted(OUT.glob('window_*.json')) + sorted(OUT.glob('orbit_*.json')):
        full = GEN/(path.name[:-5]+'.full.json')
        obj = json.loads(path.read_text())
        levels = obj['levels'] if 'levels' in obj else {'all': obj}
        if any(isinstance(r.get('notes'), dict) for r in levels.values()):
            continue
        full.write_text(json.dumps(obj))
        for r in levels.values():
            notes = sorted(r['notes'])
            r['notes'] = dict(count=len(notes), sha256_sorted=hashlib.sha256('\n'.join(notes).encode()).hexdigest(),
                              full=full.as_posix())
        path.write_text(json.dumps(obj, indent=1, sort_keys=True)+'\n')
        print(path, path.stat().st_size, flush=True)


def run(args, text, timeout=None):
    r = subprocess.run([str(EXE), *args], input=text, text=True, capture_output=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f'{args} rc={r.returncode} {r.stderr[-2000:]}')
    return r.stdout


# ------------------------------------------------------------------ independent scalar oracle
def ordinal(s, m, mode, p=P):  # W732's form
    return (2*s*(m-1)+p)//(2*p) if mode else s*m//p


def draws(sigma, n, p=P, g=G):  # pre-advance state sigma -> draws x_0..x_{n-1}
    out, s = [], sigma
    for _ in range(n):
        s = s*g % p
        out.append(s)
    return out


def rows_for(clocks, x, K, maxclock=None):
    return [[tuple(x[K*t:K*t+K]) for t in ts if maxclock is None or t < maxclock] for ts in clocks]


def fits_ord(r, m, o, mode, p):
    return all(any(ordinal(a, m, mode, p) == o for a in v) for v in r)


def forced0(r, p):
    return not (fits_ord(r, 2, 0, 1, p) or fits_ord(r, 2, 1, 1, p) or fits_ord(r, 3, 1, 1, p))


def eligible(rows, m, mode, p):
    out = []
    for r in rows:
        if not r:
            out.append(None)
            continue
        e = set(range(m))
        for v in r:
            e &= {ordinal(a, m, mode, p) for a in v}
            if not e:
                break
        out.append(e)
    return out


def match(slots, E, n, banned=()):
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
    for i in range(len(slots)):
        if not place(i, set()):
            return None
    return owner


def decide_py(rows, K, A, mode, p=P, cap=CAP, want_pools=False):
    """Independent route: stage chain of kdraw.cpp by direct per-size ordinal tests (no beta/tau)."""
    n = len(rows); top = n-A+1
    q0 = sum(1 for r in rows if r and forced0(r, p))
    if q0 >= A:
        return dict(stage=0, q0=q0)
    C, ends = A-q0, 0
    for m in range(2, top+1):
        b = [not r or fits_ord(r, m, 0, mode, p) for r in rows]
        t = [not r or fits_ord(r, m, m-1, mode, p) for r in rows]
        ends += min(sum(b), sum(t), sum(x or y for x, y in zip(b, t))//2, C)
    if ends < n-A:
        return dict(stage=1, q0=q0, ends=ends)
    E = {m: eligible(rows, m, mode, p) for m in range(2, top+1)}
    q1 = sum(1 for y in range(n) if rows[y] and all(not E[m][y] for m in E))
    if q1 >= A:
        return dict(stage=2, q0=q0, ends=ends, q1=q1)
    bound = 0
    for m in E:
        lo = n//m
        for o in range(m):
            lo = min(lo, sum(1 for y in range(n) if E[m][y] is None or o in E[m][y]))
        bound += (m-1)*lo
    if bound < n-A:
        return dict(stage=3, q0=q0, ends=ends, q1=q1, bound=bound)
    Kc = {}
    for m in E:
        k = 0
        while (k+1)*m <= n and match([(m, j) for j in range(m)]*(k+1), E, n) is not None:
            k += 1
        Kc[m] = k
    capacity = sum((m-1)*Kc[m] for m in Kc)
    base = dict(q0=q0, ends=ends, q1=q1, bound=bound, capacity=capacity)
    if capacity < n-A:
        return dict(stage=4, **base)
    sizes = sorted((m for m in Kc if Kc[m]), reverse=True)  # largest first (C++ goes smallest first)
    count = [0]
    def rec(i, rem, chosen):
        if rem == 0:
            return chosen
        if i == len(sizes):
            return None
        m = sizes[i]
        for c in range(min(Kc[m], rem//(m-1)), -1, -1):
            count[0] += 1
            if count[0] > cap:
                raise TimeoutError
            trial = chosen+[(m, j) for j in range(m)]*c
            if c and match(trial, E, n) is None:
                continue
            got = rec(i+1, rem-c*(m-1), trial)
            if got is not None:
                return got
        return None
    try:
        slots = rec(0, n-A, [])
    except TimeoutError:
        return dict(stage=7, **base)
    if slots is None:
        return dict(stage=5, **base)
    out = dict(stage=6, cover={m: sum(1 for s in slots if s == (m, 0)) for m in Kc if (m, 0) in slots}, **base)
    if want_pools:
        owner = match(slots, E, n)
        bins = {}
        for y, i in owner.items():
            bins.setdefault(slots[i], []).append(y)
        pools = []
        for m in out['cover']:
            for j in range(out['cover'][m]):
                pools.append([bins[(m, o)][j] for o in range(m)])
        used = {y for pl in pools for y in pl}
        pools += [[y] for y in range(n) if y not in used]
        out['pools'] = pools
    return out


def check_pools(rows, K, A, mode, pools, p=P):
    """Direct check of an explicit witness: disjoint cover of all ranks by A ordered pools, each member fits."""
    n = len(rows)
    assert len(pools) == A and sorted(y for pl in pools for y in pl) == list(range(n))
    for pl in pools:
        m = len(pl)
        for o, y in enumerate(pl):
            if m > 1:
                assert all(any(ordinal(a, m, mode, p) == o for a in v) for v in rows[y]), (pl, o, y)
    return True


def brute(rows, A, mode, p):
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
        return any(all(fits_ord(rows[y], m, k, mode, p) for k, y in enumerate(perm))
                   for perm in itertools.permutations(block))
    return any(all(fits(b) for b in part) for part in blocks(0, []))


def probe(cases, cap=CAP):
    text = ''
    for rows, K, A, mode, p in cases:
        text += f'{p} {len(rows)} {K} {A} {mode} {cap}\n'
        text += ' '.join(f'{len(r)} ' + ' '.join(' '.join(map(str, v)) for v in r) for r in rows) + '\n'
    out = run(['probe'], text).splitlines()
    assert len(out) == len(cases)
    res = []
    for line in out:
        v = line.split()
        res.append(dict(zip(('q0', 'ends', 'q1', 'bound', 'capacity', 'stage', 'branches'), map(int, v[:7])), cover=v[7:]))
    return res


def scan(clockmap, direction, K, first, limit, p=P, g=G, widths=WIDTHS, cap=CAP, skip=None, stopfit=0, cpu=1500, ends=0):
    n = len(next(iter(clockmap.values())))
    skip = skip or {}
    text = f'{p} {g} {first} {limit} {n} {len(widths)} {len(clockmap)} {cap} {K} {stopfit} {ends} ' + ' '.join(map(str, widths)) + '\n'
    for k, ts in clockmap.items():
        text += f'{k} {skip.get(k, 0)} ' + ' '.join(f'{len(r)} ' + ' '.join(map(str, r)) for r in ts) + '\n'
    t0 = time.monotonic()
    head, *lines = run([direction, str(cpu)], text).splitlines()
    wall = time.monotonic()-t0
    status, done, total, squares, pages, cpus, seams, refined, ends_checks, ends_refined = head.split()
    ans, notes = {}, []
    for line in lines:
        if line.startswith('# '):
            notes.append(line[2:])
            continue
        k, *rest = line.split()
        v = list(map(int, rest))
        h, st = v[:n+1], v[n+1:]
        assert sum(h) == int(done)
        cells = {}
        for i, (m, a) in enumerate((m, a) for m in 'FR' for a in widths):
            row = st[9*i:9*i+9]
            if sum(row[:8]) == 0 and int(done):
                cells[m+str(a)] = None  # skipped
                continue
            assert sum(row[:8]) == int(done)
            cells[m+str(a)] = dict(stages=dict(zip(STAGES, row[:8])), first_fit=row[8])
        ans[k] = dict(minimum_q0=next(i for i, c in enumerate(h) if c) if int(done) else None, histogram=h, cells=cells)
    return dict(direction=direction, K=K, first=first, covered=int(done), status=int(status), cpu=float(cpus), wall=wall,
                seam_checks=int(seams), refined=int(refined), ends_checks=int(ends_checks), ends_refined=int(ends_refined),
                sum=int(total), squares=int(squares), traces=ans, notes=notes)


# ------------------------------------------------------------------ inputs
def lib():
    LIB = ROOT/'scripts/work/W721/w721lib.py'
    src = LIB.read_text().split('# ---------------------------------------------------------------- hypotheses')[0]
    scope = {}
    exec(compile(src.replace('import numpy as np', ''), str(LIB), 'exec'), scope)
    return SimpleNamespace(**scope)


def traces():
    return json.loads((GEN/'traces.json').read_text())


def clocks_of(pk, n=82):
    ts = [set() for _ in range(n)]
    for row in pk:
        for t, y in enumerate(row):
            ts[y].add(t)
    return [sorted(s) for s in ts]


# ------------------------------------------------------------------ controls
def primitive_root(p):
    fac = [q for q in range(2, p) if (p-1) % q == 0 and all(q % r for r in range(2, q))]
    return next(g for g in range(2, p) if all(pow(g, (p-1)//q, p) != 1 for q in fac))


def bin_lemma(p, mmax=83):
    h = (p-1)//2
    checked = 0
    for mode in (0, 1):
        for m in range(2, mmax+1):
            for k in range(m):
                if mode == 0:
                    lo, hi = -(-k*p//m), -(-(k+1)*p//m)-1
                else:
                    lo, hi = -(-(k*p-h)//(m-1)), -(-((k+1)*p-h)//(m-1))-1
                lo, hi = max(lo, 1), min(hi, p-1)
                if lo > hi:
                    continue
                assert ordinal(lo, m, mode, p) == k == ordinal(hi, m, mode, p)
                assert 2*hi < p or 2*lo > p or (4*lo > p and 4*hi < 3*p), (p, m, k, mode)
                checked += 1
    return checked


def tiny_controls(rng):
    out = dict(cycles={}, decisions=0, feasible=0, stage_counts=[0]*8)
    for p in (11, 13, 31, 61, 101, 127):
        g = primitive_root(p)
        assert bin_lemma(p, 8) > 0
        for trial in range(3):
            K = rng.choice((3, 4, 5))
            n = rng.randint(5, 7)
            panels = rng.randint(2, 3)
            L = rng.randint(3, 7)
            if trial == 0:
                pk = [[rng.randrange(n) for _ in range(L)] for _ in range(panels)]
            else:
                A0 = rng.randint(2, n-1)
                cut = sorted(rng.sample(range(1, n), A0-1))
                perm = list(range(n)); rng.shuffle(perm)
                pools = [perm[a:b] for a, b in zip([0]+cut, cut+[n])]
                x = draws(rng.randrange(1, p), K*L, p, g)
                mode = rng.randint(0, 1)
                pk = []
                for _ in range(panels):
                    row = []
                    for t in range(L):
                        pl = rng.choice(pools)
                        row.append(pl[ordinal(x[K*t+rng.randrange(K)], len(pl), mode, p)])
                    pk.append(row)
            seen = set(itertools.chain(*pk))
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
                r = scan({'t': ts}, direction, K, first, p-1, p, g, widths)
                assert r['status'] == 0 and r['sum'] == p*(p-1)//2
                res[direction] = r['traces']['t']
            assert res['forward']['histogram'] == res['reverse']['histogram']
            for c in res['forward']['cells']:
                assert res['forward']['cells'][c]['stages'] == res['reverse']['cells'][c]['stages']
            hist = [0]*(n+1)
            stages = {mm+str(a): [0]*8 for mm in 'FR' for a in widths}
            cases = []
            for x0 in range(1, p):
                x = [x0*pow(g, j, p) % p for j in range(K*L)]
                rows = rows_for(ts, x, K)
                hist[sum(1 for rr in rows if rr and forced0(rr, p))] += 1
                for mode in (0, 1):
                    for a in widths:
                        cases.append((rows, K, a, mode, p))
            got = probe(cases)
            for (rows, K_, a, mode, pp), v in zip(cases, got):
                py = decide_py(rows, K_, a, mode, pp, want_pools=True)
                assert v['stage'] == py['stage'] and v['q0'] == py['q0'], (v, py)
                for key in ('ends', 'q1', 'bound', 'capacity'):
                    if key in py:
                        assert v[key] == py[key], (key, v, py)
                bf = brute(rows, a, mode, pp)
                assert bf == (v['stage'] == 6), (p, rows, a, mode, v, bf)
                if bf:
                    check_pools(rows, K_, a, mode, py['pools'], pp)
                stages['FR'[mode]+str(a)][v['stage']] += 1
                out['decisions'] += 1
                out['feasible'] += bf
                out['stage_counts'][v['stage']] += 1
            assert hist == res['forward']['histogram']
            for key, row in stages.items():
                assert row == [res['forward']['cells'][key]['stages'][s] for s in STAGES], (key, row)
            out['cycles'][f'{p}/{trial}'] = dict(n=n, g=g, K=K, phases=p-1, widths=widths)
    return out


def kalevala(lang):
    path = 'data/reference_texts/kalevala_english_pg5186.txt' if lang == 'EN' else 'data/reference_texts/kalevala_finnish_pg7000.txt'
    t = unicodedata.normalize('NFC', Path(path).read_text(encoding='utf-8')).upper()
    ok = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if lang == 'FI' else ''))
    s = ''.join(c if c in ok else ' ' for c in t)
    return ' '.join(s.split()), sorted(ok)+[' ']


def make_book(rng, lang, A):
    text, alpha = kalevala(lang)
    alpha = alpha+[f'#{i}' for i in range(A-len(alpha))]
    freq = {c: text.count(c) for c in alpha}
    sizes = {c: 1 for c in alpha}
    for _ in range(82-A):
        sizes[rng.choices(alpha, weights=[freq[c]+1 for c in alpha])[0]] += 1
    ranks = list(range(82)); rng.shuffle(ranks)
    pools, i = {}, 0
    for c in alpha:
        pools[c] = ranks[i:i+sizes[c]]; i += sizes[c]
    return text, alpha, pools


def encode(msgs, alpha, pools, x, K, mode, selector):
    pk = []
    for msg in msgs:
        row, h = [], 0
        for t, c in enumerate(msg):
            pick = (h % K) if selector == 'history' else (alpha.index(c)*7 + t*3) % K
            pl = pools[c]
            row.append(pl[ordinal(x[K*t+pick], len(pl), mode, P)])
            h = h*31+alpha.index(c)+7
        pk.append(row)
    return pk


def plant(rng, lang, A, mode, sigma, K):
    text, alpha, pools = make_book(rng, lang, A)
    starts = [rng.randrange(0, len(text)-200) for _ in range(9)]
    msgs = [list(text[s:s+L]) for s, L in zip(starts, LENS)]
    for group, k in [((0, 1, 2), 23), ((6, 7, 8), 19), ((4, 6, 7, 8), 8), (range(3, 9), 4), (range(9), 1)]:
        for j in group:
            msgs[j][:k] = msgs[min(group)][:k]
    x = draws(sigma, K*max(LENS))
    pk = encode(msgs, alpha, pools, x, K, mode, 'history')
    free = [[rng.choice(pools[c]) for c in msg] for msg in msgs]
    return pk, free


def plant_controls(rng):
    res = []
    for K in KS:
        for i, (lang, A) in enumerate((('EN', 27), ('FI', 30), ('EN', 37), ('FI', 37))):
            mode = (i+K) % 2
            sigma = rng.randrange(1, P)
            pk, free = plant(rng, lang, A, mode, sigma, K)
            ts = clocks_of(pk)
            x = draws(sigma, K*max(LENS))
            v, = probe([(rows_for(ts, x, K), K, A, mode, P)])
            assert v['stage'] == 6, (K, lang, A, mode, v)
            neg = {}
            for shift in (1, -1):
                xs = draws(sigma*pow(G, shift % (P-1), P) % P, K*max(LENS))
                neg[f'shift{shift:+d}'] = STAGES[probe([(rows_for(ts, xs, K), K, A, mode, P)])[0]['stage']]
            neg['free_homophones'] = STAGES[probe([(rows_for(clocks_of(free), x, K), K, A, mode, P)])[0]['stage']]
            res.append(dict(K=K, lang=lang, A=A, sampler='FR'[mode], hidden_state=sigma, true_state=STAGES[v['stage']],
                            true_q0=v['q0'], unseen_ranks=sum(1 for t in ts if not t), negatives=neg))
            print(res[-1], flush=True)
    return res


def fork_lengths(rng, trials=2000, K=4):
    """Header statistic: 20 shared letters, edit of e letters at offset 20, shared continuation; X_4."""
    w = lib()
    B = w.decks()['D']
    text, alpha, pools = make_book(rng, 'EN', 27)
    letters = alpha[:-1]
    out = {}
    for reader in ('SD-c1', 'M-F3U0'):
        for selector in ('memoryless', 'history'):
            for e in (1, 2, 3, 4):
                X = []
                for _ in range(trials):
                    s0 = rng.randrange(0, len(text)-200)
                    a = list(text[s0:s0+80]); b = list(a)
                    for j in range(20, 20+e):
                        b[j] = rng.choice([c for c in letters if c != a[j]])
                    x = draws(rng.randrange(1, P), K*80)
                    ga, gb = [], []
                    for msg, gl in ((a, ga), (b, gb)):
                        ys = encode([msg], alpha, pools, x, K, 1, selector)[0]
                        head = [66]  # c0 placeholder (equal in both)
                        gl.extend(w.enc_sd(B, ys, 1, head)[1:] if reader == 'SD-c1' else w.enc_machine(B, ys, 'F3U0', head)[1:])
                    diff = [i for i in range(80) if ga[i] != gb[i]]
                    if not diff:
                        continue
                    f = diff[0]; last = None; run_ = 0
                    for off in range(0, 41):
                        i = f+off
                        if i >= 80:
                            break
                        if ga[i] == gb[i]:
                            run_ += 1
                            if run_ == 4:
                                break
                        else:
                            run_ = 0; last = off
                    X.append(40 if run_ < 4 else min(40, last+1))
                out[f'{reader}/{selector}/e{e}'] = dict(trials=len(X), median_X4=statistics.median(X),
                                                         share_le4=sum(1 for v in X if v <= 4)/len(X))
                print(reader, selector, e, out[f'{reader}/{selector}/e{e}'], flush=True)
    return out


def controls():
    rng = random.Random(770)
    t0 = time.monotonic()
    lemma = bin_lemma(P)
    tiny = tiny_controls(rng)
    print('tiny', tiny['decisions'], tiny['feasible'], tiny['stage_counts'], flush=True)
    plants = plant_controls(rng)
    forks = fork_lengths(rng)
    save('controls.json', dict(bin_lemma_bins=lemma, tiny=tiny, plants=plants, fork_lengths=forks,
                               seconds=time.monotonic()-t0))


# ------------------------------------------------------------------ eyes and packets
STOPS = {'D9': (1465118639,), 'D': (278659395, 1914101305)}


def named():
    tr = traces(); ans = {}
    for key, v in tr.items():
        for sigma in v['stops']:
            for K in KS:
                x = draws(sigma, K*136)
                cases = [(rows_for(v['clocks'], x, K), K, a, mode, P) for mode in (0, 1) for a in WIDTHS]
                got = probe(cases)
                ans[f'{key}@{sigma}/k{K}'] = {'FR'[c[3]]+str(c[2]): dict(stage=STAGES[g['stage']], q0=g['q0'], ends=g['ends'])
                                              for c, g in zip(cases, got)}
        print(key, flush=True)
    save('named.json', ans)


def window(which, direction):
    """Levels k = 3..8. Eyes: a cell stays active up to one level past its first fit in the window.
    Nulls (which = relabel | deck): a cell stays active up to its first fit (k_w unchanged; saves time)."""
    extra = 1 if which == 'eyes' else 0
    if which == 'eyes':
        cm = {k: v['clocks'] for k, v in traces().items()}
    else:
        cm = {k: v for k, v in json.loads((GEN/'packets.json').read_text())['clocks'].items() if k.startswith(which)}
    x0 = S*G % P
    first = x0 if direction == 'forward' else x0*pow(G, WINDOW-1, P) % P
    kw = {k: {c: None for c in (m+str(a) for m, a in CELLS)} for k in cm}
    res = {}
    for K in KS:
        skip = {}
        for k in cm:
            bits = 0
            for i, c in enumerate(m+str(a) for m, a in CELLS):
                if kw[k][c] is not None and K > kw[k][c]+extra:
                    bits |= 1 << i
            skip[k] = bits
        active = {k: cm[k] for k in cm if skip[k] != 63}
        if not active:
            break
        r = scan(active, direction, K, first, WINDOW, skip=skip)
        assert r['status'] == 0 and r['covered'] == WINDOW
        for k, t in r['traces'].items():
            for c, cell in t['cells'].items():
                if cell and cell['stages']['SURVIVOR'] and kw[k][c] is None:
                    kw[k][c] = K
        res[f'k{K}'] = r
        print(which, direction, K, 'cpu %.1f' % r['cpu'], sum(1 for k in kw for c in kw[k] if kw[k][c]), flush=True)
    save(f'window_{which}_{direction}.json', dict(window=WINDOW, first_draw_phase0=x0, levels=res, k_window=kw))


def packets():
    """8 relabelled-glyph and 8 random-deck packets, read with the two closest eye traces."""
    w = lib()
    msgs = w.load_messages()
    decks = w.decks()
    ef, er = load('window_eyes_forward.json'), load('window_eyes_reverse.json')
    assert ef['k_window'] == er['k_window']
    kw = ef['k_window']
    def score(k):  # smaller = closer: sum of window thresholds (9 = none by k=8), then more fits at the threshold
        s = sum(v if v else 9 for v in kw[k].values())
        f = 0
        for c, v in kw[k].items():
            if v:
                f += ef['levels'][f'k{v}']['traces'][k]['cells'][c]['stages']['SURVIVOR']
        return (s, -f, k)
    chosen = sorted(kw, key=score)[:2]
    rules = {k: traces()[k] for k in chosen}
    out, meta = {}, {}
    def read(base, rule, mm):
        ys, fails = w.y_streams(base, mm, tuple(rule))
        return None if any(f is not None for f in fails) else ys
    for i in range(8):
        rng = random.Random(770_000+i); tries = 0
        while True:
            tries += 1
            perm = list(range(83)); rng.shuffle(perm)
            mm = [[m[0]]+[perm[c] for c in m[1:]] for m in msgs]
            got = {k: read(decks[rules[k]['base']], rules[k]['rule'], mm) for k in chosen}
            if all(v is not None for v in got.values()):
                break
        for k in chosen:
            out[f'relabel{i}/{k}'] = clocks_of(got[k])
        meta[f'relabel{i}'] = dict(seed=770_000+i, tries=tries, sha=hashlib.sha256(bytes(perm)).hexdigest())
    for i in range(8):
        rng = random.Random(770_100+i); tries = 0
        while True:
            tries += 1
            got, heads = {}, {}
            for b in ('D9', 'D'):
                head = list(decks[b][:74]); rng.shuffle(head)
                heads[b] = head+decks[b][74:]
            got = {k: read(heads[rules[k]['base']], rules[k]['rule'], msgs) for k in chosen}
            if all(v is not None for v in got.values()):
                break
        for k in chosen:
            out[f'deck{i}/{k}'] = clocks_of(got[k])
        meta[f'deck{i}'] = dict(seed=770_100+i, tries=tries)
    (GEN/'packets.json').write_text(json.dumps(dict(chosen=chosen, clocks=out)))
    save('packets.json', dict(chosen=chosen, scores={k: score(k)[:2] for k in kw}, packets=meta,
                              distinct={k: sum(map(len, v)) for k, v in out.items()}))
    print(chosen, flush=True)


def verify():
    """Python oracle + explicit pools at every first fit (forward) of each window cell; fwd/rev agreement."""
    rep = {}
    for which in ('eyes', 'relabel', 'deck'):
        f, r = load(f'window_{which}_forward.json'), load(f'window_{which}_reverse.json')
        assert f['k_window'] == r['k_window']
        clk = {k: v['clocks'] for k, v in traces().items()} if which == 'eyes' else json.loads((GEN/'packets.json').read_text())['clocks']
        checked = 0
        for lev in f['levels']:
            a, b = f['levels'][lev], r['levels'][lev]
            assert sorted(a['notes']) == sorted(b['notes'])
            for k in a['traces']:
                assert a['traces'][k]['histogram'] == b['traces'][k]['histogram']
                for c in a['traces'][k]['cells']:
                    ca, cb = a['traces'][k]['cells'][c], b['traces'][k]['cells'][c]
                    assert (ca is None) == (cb is None)
                    if ca:
                        assert ca['stages'] == cb['stages']
                        if ca['first_fit']:
                            K = a['K']; x = [ca['first_fit']*pow(G, j, P) % P for j in range(K*136)]
                            rows = rows_for(clk[k], x, K)
                            py = decide_py(rows, K, int(c[1:]), 'FR'.index(c[0]), want_pools=True)
                            assert py['stage'] == 6, (which, lev, k, c, py['stage'])
                            check_pools(rows, K, int(c[1:]), 'FR'.index(c[0]), py['pools'])
                            checked += 1
                            if which == 'eyes':
                                rep[f'{lev}/{k}/{c}'] = dict(first_draw=ca['first_fit'], q0=py['q0'], cover=py['cover'],
                                                             singletons=sum(1 for pl in py['pools'] if len(pl) == 1))
        rep[f'{which}_checked'] = checked
        print(which, checked, flush=True)
    # the current build reproduces the eye window (run on the build before the packed bound) at k = 3 and 4
    f = load('window_eyes_forward.json')
    cm = {k: v['clocks'] for k, v in traces().items()}
    for K in (3, 4):
        r = scan(cm, 'forward', K, S*G % P, WINDOW)
        old = f['levels'][f'k{K}']
        assert r['traces'] == old['traces'] and sorted(r['notes']) == sorted(old['notes'])
        rep[f'rebuild_reproduces_eye_window_k{K}'] = True
    save('verify.json', rep)


def summary():
    out = {}
    for which, files in (('eyes', ('eyes',)), ('nulls', ('relabel', 'deck'))):
        rates, kw, cpu = {}, {}, 0.0
        for name in files:
            f = load(f'window_{name}_forward.json')
            kw.update(f['k_window'])
            for lev, r in f['levels'].items():
                cpu += r['cpu']
                for k, t in r['traces'].items():
                    for c, cell in t['cells'].items():
                        if cell:
                            rates.setdefault(k, {}).setdefault(c, {})[lev] = (cell['stages']['SURVIVOR'], cell['stages']['CAPPED'])
        out[which] = dict(k_window=kw, fits=rates, cpu=cpu)
    pk = load('packets.json')
    comp = {}
    for k in pk['chosen']:
        for c in (m+str(a) for m, a in CELLS):
            eye = out['eyes']['k_window'][k][c]
            ctl = [out['nulls']['k_window'][f'{g}{i}/{k}'][c] for g in ('relabel', 'deck') for i in range(8)]
            val = lambda v: v if v else 9
            lev = f'k{eye}' if eye else None
            fr = lambda key: out['nulls']['fits'].get(key, {}).get(c, {}).get(lev, (None,))[0] if lev else None
            comp[f'{k}/{c}'] = dict(eye=eye, controls=ctl, control_min=min(map(val, ctl)), control_max=max(map(val, ctl)),
                                    lead=val(eye) < min(map(val, ctl)),
                                    eye_fits_at_eye_level=out['eyes']['fits'][k][c].get(lev, (None,))[0] if lev else None,
                                    control_fits_at_eye_level=[fr(f'{g}{i}/{k}') for g in ('relabel', 'deck') for i in range(8)])
    out['comparison'] = comp
    out['verdict_lead_cells'] = [k for k, v in comp.items() if v['lead']]
    save('summary.json', out)
    for k, v in comp.items():
        print(k, v['eye'], v['control_min'], v['control_max'], v['lead'], v['eye_fits_at_eye_level'], v['control_fits_at_eye_level'])


def ends_controls():
    """Packed end-bin bound (ends=1) must give exactly the stage counts of the plain chain (ends=0)."""
    rng = random.Random(7701)
    out = dict(tiny=0, window={})
    for p in (31, 61, 101, 127, 257):
        g = primitive_root(p)
        for trial in range(3):
            K = rng.choice((3, 4, 5)); n = rng.randint(5, 7); L = rng.randint(3, 7)
            pk = [[rng.randrange(n) for _ in range(L)] for _ in range(rng.randint(2, 3))]
            seen = sorted(set(itertools.chain(*pk))); lab = {y: i for i, y in enumerate(seen)}
            pk = [[lab[y] for y in r] for r in pk]; n = len(seen)
            if n < 4:
                continue
            ts = [sorted({t for r in pk for t, y in enumerate(r) if y == v}) for v in range(n)]
            widths = tuple(a for a in (2, 3) if a < n)
            res = []
            for direction, first in (('forward', g), ('reverse', 1)):
                for e in (0, 1):
                    r = scan({'t': ts}, direction, K, first, p-1, p, g, widths, ends=e)
                    assert r['status'] == 0
                    res.append(r['traces']['t'])
            assert res[0] == res[1] and res[2] == res[3], (p, trial, res)
            assert res[0]['histogram'] == res[2]['histogram']
            for c in res[0]['cells']:
                assert res[0]['cells'][c]['stages'] == res[2]['cells'][c]['stages'], (p, trial, c)
            out['tiny'] += 1
    x0 = S*G % P
    cm = {k: v['clocks'] for k, v in traces().items()}
    for K in (3, 4):
        a = scan(cm, 'forward', K, x0, WINDOW, ends=0)
        b = scan(cm, 'forward', K, x0, WINDOW, ends=1)
        assert a['traces'] == b['traces'] and sorted(a['notes']) == sorted(b['notes'])
        out['window'][f'k{K}'] = dict(plain_refined=a['refined'], ends_refined=b['ends_refined'], ends_checks=b['ends_checks'],
                                      cpu_plain=a['cpu'], cpu_ends=b['cpu'])
        print(K, out['window'][f'k{K}'], flush=True)
    save('ends_controls.json', out)


def orbit(K, direction, which='chosen'):
    """Whole orbit (all p-1 states) at level K, packed end-bin bound, for cells whose window threshold exceeds K."""
    ef = load('window_eyes_forward.json')
    tr = traces()
    keys = load('packets.json')['chosen'] if which == 'chosen' else list(tr)
    skip, cm = {}, {}
    for k in keys:
        bits = 0
        for i, c in enumerate(m+str(a) for m, a in CELLS):
            kw = ef['k_window'][k][c]
            if kw is not None and kw <= K:
                bits |= 1 << i
        if bits != 63:
            skip[k] = bits; cm[k] = tr[k]['clocks']
    first = S*G % P if direction == 'forward' else 1
    r = scan(cm, direction, K, first, P-1, skip=skip, ends=1)
    if r['status'] == 0:
        assert r['sum'] == P*(P-1)//2 and r['squares'] == (P-1)*P*(2*P-1)//6 % 2**64
    r['skip'] = skip
    save(f'orbit_k{K}_{which}_{direction}.json', r)
    print('orbit', K, direction, r['status'], r['covered'], r['cpu'], r['ends_refined'], flush=True)


def dlog(h, p=P, g=G):
    """Discrete log base g by Pohlig-Hellman (p-1 = 2*3^2*7*11*31*151*331)."""
    fac, n, x = {2: 1, 3: 2, 7: 1, 11: 1, 31: 1, 151: 1, 331: 1}, p-1, 0
    for q, e in fac.items():
        qe = q**e
        r = next(r for r in range(qe) if pow(g, r*(n//qe), p) == pow(h, n//qe, p))
        M = n//qe
        x += r*M*pow(M, -1, qe)
    x %= n
    assert pow(g, x, p) == h % p
    return x


def orbit_gap(direction):
    """States not covered by either capped k=3 orbit traversal: first draws g^1 .. g^(a-1), a = log_g(S*G)."""
    f, r = load('orbit_k3_chosen_forward.json'), load('orbit_k3_chosen_reverse.json')
    a, n = dlog(S*G % P), P-1
    assert f['first'] == S*G % P and r['first'] == 1
    assert a + f['covered'] <= n and r['covered'] <= n - a  # forward [a, a+F), reverse {0} and [n-R+1, n)
    gap = a - 1
    tr = traces()
    cm = {k: tr[k]['clocks'] for k in f['skip']}
    first = G if direction == 'forward' else pow(G, gap, P)
    res = scan(cm, direction, 3, first, gap, skip=f['skip'], ends=1)
    res.update(skip=f['skip'], log_first_draw_deal=a, forward_covered=f['covered'], reverse_covered=r['covered'],
               overlap_both=max(0, a + f['covered'] - (n - r['covered'] + 1)), gap_states=gap)
    save(f'orbit_k3_gap_{direction}.json', res)
    print('gap', direction, res['status'], res['covered'], res['cpu'], flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    action = sys.argv[1]
    if action == 'controls':
        controls()
    elif action == 'named':
        named()
    elif action == 'window':
        window(sys.argv[2], sys.argv[3])
    elif action == 'packets':
        packets()
    elif action == 'verify':
        verify()
    elif action == 'summary':
        summary()
    elif action == 'compact':
        compact()
    elif action == 'ends_controls':
        ends_controls()
    elif action == 'orbit_gap':
        orbit_gap(sys.argv[2])
    elif action == 'orbit':
        orbit(int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'chosen')
    else:
        raise ValueError(action)


if __name__ == '__main__':
    main()
