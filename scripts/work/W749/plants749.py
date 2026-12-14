"""Small placement oracle, full-size plants, and direct native regression cases."""
from itertools import permutations, product, combinations
import random
import subprocess
from time import perf_counter
from common import I, L, V, CELLS, TMP, ALPH, emit, machine, save, books, registry, naming, clock


def enc(c, prev, xs, X, k):
    # Physical deletion. The caller independently checks with slots and Schrage steps.
    s = c.stop
    g = prev
    j = 0
    seq = []
    for x in xs:
        u = L.G*s % L.P
        rank = (X[x]+k[j]+L.R(c.NL, u)) % c.NL
        row = list(c.B)
        row.remove(g)
        g = row[rank]
        seq.append(g)
        if x == len(X)-1:
            j, s = 0, c.stop
        else:
            j, s = j+1, c.nxt(u, g)
    return seq


def trace(m, seqs, prev, k, space, W):
    """Absolute positions, keeping the complete sequence up to the first structural error."""
    trace = []
    for seq in seqs:
        s, j, g = m.stop, 0, prev
        for glyph in seq:
            u = I.step(s)
            x = (m.index_of(g, glyph)-I.rounded(m.NL, u)-k[j]) % m.NL
            if x == space:
                if not j:
                    return trace, 1
                s, j = m.stop, 0
            else:
                if j == W:
                    return trace, 2
                s, j = m.advance(u, glyph), j+1
                if s == 0:
                    return trace, 3
            trace.append(x)
            g = glyph
    return trace, 0


def codes(row, space, caps):
    xs, fault = row
    used = {space}
    result = [8*len(xs) + fault] * 3
    for i, x in enumerate(xs):
        if x not in used:
            for j, cap in enumerate(caps):
                if len(used) == cap+1:
                    result[j] = 8*i+4
            used.add(x)
    return result


def tiny(cases, rng, stats):
    # No support test in the oracle. Try every explicit X, including unused names.
    for m, W in [(4,3), (5,2)]:
        keys = list(product(range(m), repeat=W+1))
        caps = [1,2,m-1]
        for mode in range(8):
            b = rng.sample(range(m+1),m+1)
            c = L.Cell(b, rng.randrange(1,L.P), 'c1',
                       ('add','mul')[mode%2], ('gl','sl')[(mode//2)%2])
            prev = b[0]
            if mode < 4:
                seqs = []
                for n in (6,4):
                    seq = []
                    g = prev
                    for _ in range(n):
                        g = rng.choice(c.lists[g])
                        seq.append(g)
                    seqs.append(seq)
            else:
                X = rng.sample(range(m),3)
                k = rng.choice(keys)
                seqs = [enc(c, prev, xs, X, k) for xs in ([1,2,0,1,2,0],[1,0,2,1])]
            exp = []
            for h in keys:
                results = set()
                for space in range(m):
                    k = [(v-space)%m for v in h]
                    xs, fault = trace(machine(c),seqs,prev,k,space,W)
                    want = codes((xs, fault), space, caps)
                    for i, limit in enumerate(caps):
                        best = -1
                        for injection in permutations([x for x in range(m) if x != space], limit):
                            alphabet = injection+(space,)
                            length = next((t for t,x in enumerate(xs) if x not in alphabet),len(xs))
                            best = max(best,length)
                            stats['tiny_injections'] += 1
                        code = best*8 + (fault if best == len(xs) else 4)
                        assert code == want[i]
                        stats['tiny_pass'] += (code%8 == 0)
                    results.add(tuple(want))
                assert len(results) == 1
                exp.append(list(results.pop()))
            cases.append((c, seqs, prev, W, caps, keys, exp))
            stats['tiny_keys'] += len(keys)


def add(cases, c, seqs, prev, k, space, W=32, caps=(26,29,36)):
    exp = codes(trace(machine(c),seqs,prev,k,space,W),space,caps)
    h = [(v+space)%c.NL for v in k]
    cases.append((c, seqs, prev, W, caps, [h], [exp]))
    return exp


def bilingual(cases, rng, stats):
    texts = books()
    examples = ['THE CHILDREN WILL RETURN TO THE LAKE WHEN THE ICE HAS MELTED',
                'LAPSET PALAAVAT JÄRVELLE KUN JÄÄ ON SULANUT']
    assert all(t[0]!=len(a)-1 for t,a in zip(texts,ALPH.values()))
    words = list(registry())
    for i,c in enumerate(CELLS):
        prev = c.B[0] if c.frame=='c1' else 5
        for l,alpha in enumerate(ALPH.values()):
            A = len(alpha)
            sp = A-1
            X = rng.sample(range(82), A)
            assert max(X)-min(X)+1 > A
            xs = [alpha.index(ch) for ch in examples[l]]
            panels = [xs, xs+[sp], list(range(sp))+[0]*(32-sp)+[sp],
                      [1]*32]
            text = texts[l]
            for n in [98,102,117,136,113]:
                while True:
                    a = rng.randrange(10000,len(text)-n)
                    excerpt = text[a:a+n]
                    if text[a-1] == sp and max(map(len,L.render(excerpt,A).split()))<=32:
                        break
                panels.append(excerpt)
            # All three progressing periods, a flat 4-cycle and a fixed registry key.
            for d in range(5):
                if d:
                    b = [81]+[rng.randrange(82) for _ in range(d-1)]
                    q = rng.randrange(1,82) if d<4 else 0
                    k = [(b[j%d]+q*(j//d))%82 for j in range(33)]
                    X1 = X
                else:
                    w = words[(71*i+17*l)%len(words)]
                    k, X1 = clock(w), naming(w,alpha)
                seqs = [enc(c, prev, x, X1, k) for x in panels]
                equations = []
                for seq,xs in zip(seqs,panels):
                    tr, f = trace(machine(c),[seq],prev,k,X1[sp],32)
                    assert not f and tr == [X1[x] for x in xs]
                    eq,fail,_ = V.equations(xs,0,len(xs),V.table(c,seq,prev,n=len(seq)),A)
                    assert fail is None and all((X1[x]+k[j])%82 == a for x,j,a in eq)
                    equations.append(eq)
                    stats['plant_characters'] += len(seq)
                ok, _, uf, joined = V.system_ok(equations, A)
                assert ok
                Y, kk = V.assignment(uf,*joined,A,32)
                assert all(enc(c,prev,x,Y,kk) == seq for x,seq in zip(panels,seqs))
                exp = add(cases,c,seqs,prev,k,X1[-1])
                assert (exp[l:] == [sum(map(len,seqs))*8]*(3-l))
                stats['plant_packets'] += 1


def boundaries(cases, rng, stats):
    for c in CELLS:
        prev = c.B[0] if c.frame=='c1' else 5
        k = [(79+77*j)%82 for j in range(33)]
        for idx,cap in enumerate((26,29,36)):
            X = rng.sample(range(82),cap+2)
            # Each proper pair fits. The full union has cap+1.
            xs = [list(range(g,cap+1,3)) for g in range(3)]
            seqs = [enc(c,prev,x,X,k) for x in xs]
            for i,j in combinations(range(3),2):
                assert add(cases,c,[seqs[i],seqs[j]],prev,k,X[-1])[idx]%8 == 0
            exp = add(cases,c,seqs,prev,k,X[-1])
            assert exp[idx] == 8*cap+4
            stats['third_panel_conflicts'] += 1
        for xs,code in [([1],1),([0,1,1],17),([0]*33,32*8+2),([0]*32+[1],33*8)]:
            seq = enc(c,prev,xs,[2,76],k)
            assert add(cases,c,[seq],prev,k,76) == [code]*3
            stats['word_edges'] += 1
    for mode in ['gl','sl']:
        for delta in [-1,0,1]:
            B = rng.sample(range(83),83)
            target = 50 if mode == 'gl' else B[50]
            prev = (target+1)%83
            u = L.P-51+delta
            c = L.Cell(B, u*pow(16807,-1,L.P)%L.P, 'c1', 'add', mode)
            assert c.nxt(u,target) == delta%L.P == machine(c).advance(u,target)
            k = [0]*33
            x = (c.idx[prev][target]-L.R(82,u))%82
            assert add(cases,c,[[target]],prev,k,(x+1)%82) == [8 if delta else 3]*3
            stats['state_edges'] += 1
            # At the second glyph a would-be zero letter update is legal for a space.
            g = (target+2)%83
            q = pow(16807,-1,L.P)
            c = L.Cell(B, (c.stop-c.z(prev))*q%L.P, "c1", "add", mode)
            a = (c.idx[g][prev]-L.R(82,L.G*c.stop%L.P))%82
            k[0]=(a-x-1)%82
            assert add(cases,c,[[prev,target]],g,k,x) == [16]*3
            stats['state_edges'] += 1


def check_native(cases):
    expected = []
    tmp = TMP / 'checks.txt'
    with tmp.open('w') as f:
        print(len(cases),file=f)
        for c,seqs,prev,W,caps,keys,exp in cases:
            emit(f,c,seqs,prev,W)
            print(len(keys),*caps,file=f)
            for k in keys:
                print(*k,file=f)
            expected.extend(exp)
    for name in ['segments','events']:
        with tmp.open('r') as f:
            stdout = subprocess.check_output([TMP/name,'check'],stdin=f,text=True)
        got = [list(map(int,row.split())) for row in stdout.splitlines()]
        assert len(got)==len(expected)
        for i,(x,y) in enumerate(zip(got,expected)):
            assert x==y, (name,i,x,y)
    return len(expected)


if __name__ == '__main__':
    from collections import Counter
    t = perf_counter()
    cases, rng, stats = [], random.Random(749), Counter()
    tiny(cases, rng, stats)
    bilingual(cases,rng,stats)
    boundaries(cases,rng,stats)
    stats['per_native'] = check_native(cases)
    stats['seconds'] = round(perf_counter()-t,4)
    print(dict(stats))
    save('controls',stats)
