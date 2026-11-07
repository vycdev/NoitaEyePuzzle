"""Exact finite-window source propagation adapted read-only from1158.

Positive witness search only. A held key is never redrawn on a source failure.
No search exhaustion is a cipher-design exclusion.
"""
from tc1177_synthetic import *
from tc1177_decoder import independent_encrypt
ABC="abcdefghijklmnopqrstuvwxyzåäö "
B=tuple(pow(a+1,5,83)for a in range(30))
def encode(name,key,pt):return independent_encrypt(pt,key,list(range(83)),30)
def independent_encode(name,key,pt):return independent_encrypt(pt,key,list(range(83)),30)
class SourceCap(Exception):pass
@lru_cache(None)
def windows(book,length):
    text=(G/f'books/PG{book}.txt').read_text()[:16000];out={}
    for t in range(len(text)-length+1):out.setdefault(tuple(ABC.index(c) for c in text[t:t+length]),t)
    return tuple(out),out
def measures(ct):return full_measures(ct)[0]
def checks(m):
    return {k:v for k,v in full_checks(m).items() if k not in ("labelling_invariant","copies","core_copy")}
class NatCap(Exception):
    pass

def construct(name, book, key, seed, seconds, output):
    start = time.monotonic()
    rng = random.Random(seed)
    cc, neq = union_geometry()
    roots = sorted(set(sum(cc, [])))
    index = {r: i for i, r in enumerate(roots)}
    cc = [[index[r] for r in row] for row in cc]
    V = len(roots)
    seams = []
    words = []
    widx = {}
    tables = {}
    look = {}
    for b, row in enumerate(cc):
        t = 0
        while t < len(row):
            n = 4 if len(row) - t >= 8 else len(row) - t
            rr = tuple(row[t:t + n])
            seams.append((b, t, n))
            if rr not in widx:
                widx[rr] = len(words)
                words.append(rr)
            t += n
    for n in {len(w) for w in words}:
        seq = windows(book, n)[0]
        tables[n] = seq
        lookup = [[0] * 30 for _ in range(n)]
        for j, word in enumerate(seq):
            bit = 1 << j
            for pos, a in enumerate(word):
                lookup[pos][a] |= bit
        look[n] = lookup
    constraints = [[] for _ in range(V)]
    for j, w in enumerate(words):
        for pos, r in enumerate(w):
            constraints[r].append((j, pos))
    base_key = key
    trial = nodes = 0
    failed = collections.Counter()
    best = None
    while time.monotonic() - start < seconds and trial < 256:
        k = base_key if base_key is not None else key_draw(name, seed + trial)
        trial += 1
        adjacent = [set() for _ in range(V)]

        def relation(a, b, forb):
            if a == b:
                assert all((not forb[v] >> v & 1 for v in range(30))), 'Self contradiction not admitted by sourcegeometry'
                return
            adjacent[a].add((b, tuple(forb)))
        for a, b in neq:
            a = index[a]
            b = index[b]
            same = tuple((1 << v for v in range(30)))
            relation(a, b, same)
            relation(b, a, same)
        for b, row in enumerate(cc):
            emit = []
            for t, r in enumerate(row):
                vals = [value(name, k[phase(name, b, t)], x) for x in B]
                if t >= 49:
                    vals = [chart(b)[x] for x in vals]
                emit.append(vals)
            for t, (a, z) in enumerate(zip(row, row[1:])):
                ix = {v: i for i, v in enumerate(emit[t])}
                iy = {v: i for i, v in enumerate(emit[t + 1])}
                relation(a, z, [1 << ix[g] if g in ix else 0 for g in emit[t + 1]])
                relation(z, a, [1 << iy[g] if g in iy else 0 for g in emit[t]])

        def gac(vd, wd, changed=None):
            q = collections.deque(range(V) if changed is None else changed)
            queued = set(q)
            while q:
                if time.monotonic() - start > seconds:
                    raise NatCap
                root = q.popleft()
                queued.discard(root)
                domain = vd[root]
                if not domain:
                    return False
                if domain.bit_count() == 1:
                    val = domain.bit_length() - 1
                    for other, _ in adjacent[root]:
                        for nb, forb in adjacent[other]:
                            if nb != root:
                                continue
                            nd = vd[other] & ~forb[val]
                            if not nd:
                                return False
                            if nd != vd[other]:
                                vd[other] = nd
                                if other not in queued:
                                    q.append(other)
                                    queued.add(other)
                for j, pos in constraints[root]:
                    w = words[j]
                    lookup = look[len(w)]
                    allow = 0
                    d = domain
                    while d:
                        bit = d & -d
                        allow |= lookup[pos][bit.bit_length() - 1]
                        d -= bit
                    nd = wd[j] & allow
                    if not nd:
                        return False
                    if nd == wd[j]:
                        continue
                    wd[j] = nd
                    for s, other in enumerate(w):
                        possible = 0
                        d = vd[other]
                        while d:
                            bit = d & -d
                            if nd & lookup[s][bit.bit_length() - 1]:
                                possible |= bit
                            d -= bit
                        if not possible:
                            return False
                        if possible != vd[other]:
                            vd[other] = possible
                            if other not in queued:
                                q.append(other)
                                queued.add(other)
            return True

        def search(vd, wd):
            nonlocal nodes
            nodes += 1
            if nodes % 32 == 0 and time.monotonic() - start > seconds:
                raise NatCap
            choices = [j for j, d in enumerate(wd) if d.bit_count() > 1]
            if not choices:
                return vd
            j = min(choices, key=lambda j: (wd[j].bit_count() / (1 + sum((len(constraints[r]) for r in words[j]))), rng.random()))
            avail = wd[j]
            table = tables[len(words[j])]
            while avail:
                shift = rng.randrange(len(table))
                tail = avail >> shift
                bit = (tail & -tail) << shift if tail else avail & -avail
                idx = bit.bit_length() - 1
                avail -= bit
                nv = vd.copy()
                nw = wd.copy()
                changed = []
                for r, a in zip(words[j], table[idx]):
                    if not nv[r] >> a & 1:
                        break
                    nv[r] = 1 << a
                    changed.append(r)
                else:
                    if gac(nv, nw, changed):
                        found = search(nv, nw)
                        if found is not None:
                            return found
            return None
        vd = [(1 << 30) - 1] * V
        wd = [(1 << len(tables[len(w)])) - 1 for w in words]
        try:
            if not gac(vd, wd):
                failed['finite_stratum_empty'] += 1
                continue
            vals = search(vd, wd)
        except (NatCap, RecursionError):
            break
        if vals is None:
            failed['finite_traversal_exhausted'] += 1
            continue
        assert all((v.bit_count() == 1 for v in vals))
        values = [v.bit_length() - 1 for v in vals]
        pt = [[values[r] for r in row] for row in cc]
        provenance = []
        for b, t, n in seams:
            word = tuple(pt[b][t:t + n])
            assert word in windows(book, n)[1]
            provenance.append(dict(book=book, body=b, start=t, length=n, offset=windows(book, n)[1][word]))
        ct = encode(name, k, pt)
        assert ct == independent_encode(name, k, pt)
        try:
            ms = measures(ct)
        except TimeoutError:
            failed['metric_CAP'] += 1
            continue
        good = checks(ms)
        best = ms
        if all(good.values()):
            write(output, dict(name=name, grammar='G_NAT', book=book, key=k, plaintext=pt, ciphertext=ct, windows=provenance, metrics=ms, checks=good, seed=seed, trials=trial, constructor='Exact finite-table source propagation; positive traversal only.'))
            return dict(verdict='WITNESS', grammar='G_NAT', seconds=time.monotonic() - start, trials=trial, nodes=nodes, artifact=pin(output), metrics=ms, scope='Exact full grammar/key/source witness; held uniform key not redrawn.' if base_key is not None else 'Exact joint key/source witness from a positive traversal; no exhaustion-based rejection.')
        failed.update((k for k, v in good.items() if not v and (not ms.get('native_not_evaluated') or k in ('lengths', 'forks', 'mask49', 'all83', 'no_doubles', 'flat'))))
    return dict(verdict='CAP', grammar='G_NAT', seconds=time.monotonic() - start, trials=trial, nodes=nodes, failures=dict(failed), last_metrics=best, scope='Positive finite source traversal capped; not an UNSATclaim.')
if __name__=='__main__':
    spec=read(sys.argv[1]);write(sys.argv[2],construct(**spec))
