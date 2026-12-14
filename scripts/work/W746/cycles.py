"""Remove every multi-successor group. Keep only the proof steps needed to replay."""
from itertools import product
from random import Random
from time import process_time, monotonic
import hashlib
import difference as D
import traces as T
from main import palette


def reduced(ev, back, C):
    groups = T.grouped(ev)
    main = {e:D.bits((vals[0][1]-c)%82 for c in C)
            for e, vals in groups.items() if len(set(z for p,z in vals)) == 1}
    check = T.reverse_constraints(back, 3, C, 'free')
    # A finite set meets a different translate in fewer elements unless
    # periodic. Check distinct z explicitly even for FI30 spread (period 41).
    for t in range(max(map(len,back))):
        pairs = set(row[t] for row in back if len(row)>t)
        for g,z in pairs:
            if sum(h==g for h,x in pairs)>1:
                check.pop((g,83+t),None)
    assert set(main)==set(check)
    assert all(set(D.members(v))==check[k] for k,v in main.items())
    return main, check


def trim(steps):
    a, _, b = steps[-1]
    needed = {tuple(sorted((a,b)))}
    result = []
    for a,b,c in reversed(steps):
        if tuple(sorted((a,c))) in needed:
            result.append((a,b,c))
            needed.add(tuple(sorted((a,b))))
            needed.add(tuple(sorted((b,c))))
    return result[::-1],needed


def test():
    # Project synthetic ciphertext constraints without retaining true shifts.
    rng = Random(746)
    stats = dict(tiny=0,plants=0,retained=0)
    for i in range(128):
        m = 5
        edges = {(a,b):rng.randrange(1,1<<m) for a in range(2) for b in (2,3)}
        rev = {e:set(D.members(v)) for e,v in edges.items()}
        expected = any(all((x[a]-x[b])%m in v for (a,b),v in rev.items())
                       for x in product(range(m), repeat=4))
        sol, proof = D.Solver(m).solve(edges)
        if proof and proof[1]=='empty':
            steps,used = trim(proof[0])
            proof = steps,'empty',None
            rev = {e:v for e,v in rev.items() if e in used}
        D.verify(m,rev,sol,proof)
        assert expected==(sol is not None)
        stats['tiny']+=1
    for conf in T.configs():
        B, fp, F, _, _ = T.material(conf,max(T.LENGTHS)-conf[1])
        for lang, rule in T.CELLS:
            C = palette(lang,rule)
            h = {i:rng.randrange(82) for i in range(83)}
            k = rng.sample(range(82),82)+[rng.randrange(82) for _ in range(len(F)-82)]
            k[-1] = (k[0]+1)%82
            assert all(k[d:]!=k[:-d] for d in range(1,len(k)))
            sol = h | {t+83:-v%82 for t,v in enumerate(k)}
            src = T.book(lang)
            wires = []
            for p,n in enumerate(T.LENGTHS):
                pos = rng.randrange(len(src)-n)
                w = [T.L.C0[p],66,5][:conf[1]]
                g = fp
                for t,c in enumerate(src[pos:pos+n-conf[1]]):
                    z = C[T.L.ALPHA[lang].index(c)]+h[g]+k[t]
                    g = [x for x in B if x!=g][int(F[t,z%82])]
                    w.append(g)
                wires.append(w)
            edges, rev = reduced(*T.trace(conf,wires), C)
            D.verify(82,rev,sol,None)
            stats['plants']+=1
            stats['retained']+=len(edges)
    return stats


def replay_retained(conf,wires,edges,sol,C):
    st = conf[1]
    B,fp,_,_,J = T.material(conf,max(map(len,wires))-st)
    for w in wires:
        g = fp
        for t,card in enumerate(w[st:]):
            if (g,83+t) in edges:
                row = [x for x in B if x!=g]
                assert card in {row[J[t][(x+sol[g]-sol[83+t])%82]] for x in C}
            g = card


def run():
    begin, wall = process_time(), monotonic()
    report = dict(controls=test(), cells={})
    print(report,flush=True)
    wires = T.inputs()
    for conf in T.configs():
        ev,back = T.trace(conf,wires)
        for lang, rule in T.CELLS:
            key = '/'.join((T.label(conf),lang,rule))
            C = palette(lang,rule)
            edges,rev = reduced(ev,back,C)
            start = process_time()
            s = D.Solver(82, seconds=min(18,1495-(start-begin)))
            entry = dict(edges=len(edges))
            try:
                sol,proof = s.solve(edges)
                if proof and proof[1]=='empty':
                    steps,used = trim(proof[0])
                    proof = steps,'empty',None
                    rev = {e:v for e,v in rev.items() if e in used}
                    entry.update(core=len(rev), steps=len(steps))
                    if len(steps) <= 900:
                        entry["path"] = steps
                    else:
                        entry["sha256_triples"] = hashlib.sha256(bytes(x for tri in steps for x in tri)).hexdigest()
                D.verify(82,rev,sol,proof,seconds=min(10,1495-(process_time()-begin)))
                if sol is not None:
                    replay_retained(conf,wires,edges,sol,C)
                entry['status'] = 'SAT' if sol is not None else proof[1]
            except D.Cap:
                entry['status'] = 'UNKNOWN'
            entry.update(splits=s.splits,updates=s.updates,cpu=process_time()-start)
            print(key,{k:v for k,v in entry.items() if k!='path'},flush=True)
            report['cells'][key] = entry
    report.update(cpu=process_time()-begin,wall=monotonic()-wall)
    T.save('cycles',report)


if __name__ == '__main__':
    run()
