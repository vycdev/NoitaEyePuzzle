"""Finite reference tables and Finnish planted examples. No Eye strings."""
from collections import Counter
import itertools as it
import time

from inputs806 import I, L, STATES, rng, source, save
from ordered import decide

MODES = ('free','pause','always')


def emit(book, text, g, seed, mode, trace=None):
    prev = g
    prefix = []
    for t,x in enumerate(text):
        pool = [i for i,y in enumerate(book) if y == x and i != prev]
        if not pool:
            return None
        if trace is not None:
            if len(pool) == 1:
                trace['single' if book.count(x) == 1 else 'double_pause'] += 1
            if prev >= 0 and book[prev] == x:
                trace['delete' if t else 'initial_delete'] += 1
            if g >= 0 and x == book[g]:
                trace['g_used'] += 1
        if len(pool)>1 or mode == 'always':
            seed = I.step(seed)
        v = pool[I.draw(len(pool),seed)]
        if trace is not None and prev >= 0 and book[prev] == x:
            trace['lower' if prev < v else 'upper'] += 1
        prefix.append(v)
        prev = v
    return bytes(prefix)


def layouts(sizes):
    n = sum(sizes)
    for blocks in I.partitions(list(range(n))):
        if len(blocks) != len(sizes):
            continue
        for perm in it.permutations(blocks):
            if tuple(map(len,perm)) == sizes:
                owner = {z:x for x,vs in enumerate(perm) for z in vs}
                yield bytes(owner[i] for i in range(n))


def reference(books,texts,g,s,mode):
    pairs = set()
    for b in books:
        if mode == 'free':
            def available(vs):
                return vs[0] != g and all(a != c for a,c in zip(vs,vs[1:]))
            opts = []
            for t in texts:
                choices = [[i for i,y in enumerate(b) if y == x] for x in t]
                opts.append([bytes(v) for v in it.product(*choices) if available(v)])
            pairs.update(it.product(*opts))
        else:
            c = tuple(emit(b,t,g,s,mode) for t in texts)
            if None not in c:
                pairs.add(c)
    return pairs


def check(sizes, events, g, s, mode, expected=None):
    answers = [decide(sizes,events,g,s,mode,r) for r in range(2)]
    assert (answers[0] == 'ok') == (answers[1] == 'ok'), (sizes,events,g,s,mode,answers)
    if expected is not None:
        assert (answers[0] == 'ok') == expected, (sizes,events,g,s,mode,answers,expected)
    return answers[0]


def tiny():
    counts = Counter()
    sample = rng('tiny')
    for sizes in ((1,2),(2,2),(1,1,2),(1,2,3),(1,2,2,3)):
        n = sum(sizes)
        books = list(layouts(sizes))
        counts['layouts'] += len(books)
        if n <= 4:
            for g in range(-1,n):
                for i,s in enumerate(STATES.values()):
                    for flat in it.product(range(len(sizes)),repeat=3):
                        texts = (bytes(flat[:2]),bytes(flat[2:]))
                        for mode in MODES:
                            good = reference(books,texts,g,s,mode)
                            for c in it.product(range(n),repeat=3):
                                wires = (bytes(c[:2]),bytes(c[2:]))
                                code = check(sizes,tuple(zip(wires,texts)),g,s,mode,wires in good)
                                counts['all_'+code] += 1
        else:
            for k in range(90):
                s = sample.choice(list(STATES.values()))
                g = sample.randrange(-1,n)
                mode = MODES[k%3]
                while True:
                    texts = tuple(bytes(sample.choices(range(len(sizes)), k=sample.randint(2,6))) for _ in range(2))
                    if mode != 'free' or sum(map(len,texts)) <= 7:
                        break
                good = reference(books,texts,g,s,mode)
                wires = tuple(bytes(sample.choices(range(n), k=len(t))) for t in texts)
                checks = [wires]
                if good:
                    target = sample.choice(sorted(good))
                    j = sample.randrange(len(target[0]))
                    checks.extend([target, (target[0][:j]+bytes([sample.randrange(n)])+target[0][j+1:],target[1])])
                for w in checks:
                    code = check(sizes,tuple(zip(w,texts)),g,s,mode,w in good)
                    counts['larger_'+code] += 1
    return counts


def exercise(data, starts, sizes):
    gen = rng('Finnish-pairs')
    seq = [data[i:i+64] for i in starts]
    singles = [t for t in seq if sizes[t[0]] == 1]
    doubles = [t for t in seq if sizes[t[0]] == 2]
    two_pause = [t for t in seq if any(x == y and sizes[x] == 2 for x,y in zip(t,t[1:]))]
    assert singles and doubles and two_pause
    base = [x for x,m in enumerate(sizes) for _ in range(m)]
    stats = Counter()
    rows = []
    cases = []
    for d,(B,s) in I.starts().items():
        for f in (1,3):
            g = -1 if f == 1 else B.index(5)
            for k in range(8):
                mode = 'always' if k == 5 else 'pause'
                for trial in range(500):
                    a = gen.choice([seq,seq,singles,two_pause,doubles,seq,seq,singles][k])
                    b = a if k == 1 else gen.choice(seq)
                    gen.shuffle(base)
                    book = bytes(base)
                    if g >= 0 and k in (4,7):
                        dst = book.index(a[0])
                        base[dst],base[g] = base[g],base[dst]
                        book = bytes(base)
                    trace = Counter()
                    w = emit(book,a,g,s,mode,trace)
                    if k == 7:
                        if f == 3:
                            assert w is None
                            # This known book has only card 5 for the first letter.
                            # Asking to print that card at reset is also impossible
                            # with *any* replacement book.
                            w = bytes([g])*64
                        else:
                            # No initial ban at c1. A distinct second card for
                            # a doubled single-card letter remains impossible.
                            a = a[:1]+a[:63]
                            w = bytes(range(64))
                    elif w is None:
                        continue
                    if k == 6:
                        gen.shuffle(base)
                    other = bytes(base)
                    z = emit(other,b,g,s,mode,trace)
                    if z is None:
                        continue
                    if k == 6 and not any(x != y and c == e for c,x in zip(w[:24],a) for e,y in zip(z[:20],b)):
                        continue
                    if k < 7:
                        if mode == 'pause':
                            for t,p,q in ((a,book,w),(b,other,z)):
                                pools = [[i for i,u in enumerate(p) if u == x] for x in range(len(sizes))]
                                physical = L.encode_pause(B,pools,[t],s,'c'+str(f),[B[74]])
                                assert physical[0][f:] == [B[i] for i in q]
                        assert check(sizes,[(w,a)],g,s,mode,True) == 'ok'
                        assert check(sizes,[(z,b)],g,s,mode,True) == 'ok'
                    events = ((w,a),(z,b))
                    for i,j in ((24,20),(40,40),(64,64)):
                        why = check(sizes,[(w[:i],a[:i]),(z[:j],b[:j])],g,s,mode,k < 6)
                    if k < 6:
                        stats.update(trace)
                        stats[mode+'_positive'] += 1
                    elif k == 6:
                        stats['incompatible'] += 1
                    else:
                        stats['forbidden_start' if f == 3 else 'impossible_double'] += 1
                    rows.append([d,f,k,mode,why])
                    cases.append((events,g,s,mode,k))
                    break
                else:
                    raise AssertionError((d,f,k))
    assert all(stats[x] for x in ('single','double_pause','initial_delete','lower','upper','forbidden_start'))
    return dict(counts=stats, cases=rows),cases


if __name__ == '__main__':
    start = time.process_time()
    counts = tiny()
    print(counts,flush=True)
    data, starts, sizes, info = source()
    full,cases = exercise(data,starts,sizes)
    print(info,full['counts'])
    save('controls.json',dict(tiny=counts,source=info,full=full,cpu=time.process_time()-start))
