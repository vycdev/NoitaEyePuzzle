"""Known paths, unrestricted trials and impossible joins for the panel-specific tape."""
from collections import Counter
from itertools import combinations
from core import (IDS, L, base, old, prepare, keyed, ROUTES, RULES, rng, clock,
                  encode, verify, fmt, tapes, invoke, save)


def patterns(c, r, book):
    js = old.plants.texts(r, book, c)
    # Copy W790's five forks, keeping W756 lengths adjusted to frame.
    for i, n in enumerate(old.plants.LENGTHS):
        js[i] = js[i][:n+1-c.frame]
    for col, group, parts in [
        (3, range(9), [0,0,0,1,1,1,1,1,1]),
        (6, range(3,9), [0,1,2,1,1,1]),
        (10, [4,6,7,8], [0,1,1,1]),
        (21, [6,7,8], [0,1,2]),
        (25, [0,1,2], [0,1,2])]:
        t = col-c.frame
        v = r.sample(range(30), max(parts)+1)
        for i, a in zip(group, parts):
            js[i][:t] = js[group[0]][:t]
            js[i][t] = v[a]
    return js


def history(c, wires, rule):
    kk = tapes(c, wires, rule)[0]
    late = wraps = reuse = 0
    z = [w[c.frame:-1] for w in wires]
    for row in z:
        past = {}
        for t, g in enumerate(row,1):
            v = past.get(g, 0)
            reuse += g in past
            late += t>=90 and g in past
            wraps += v+c.tape[t] >= 30
            past[g] = (v+c.tape[t]) % 30
    opposing = sum(a==b and kk[i][t]!=kk[j][t] for i,j in combinations(range(9),2)
                   for t,(a,b) in enumerate(zip(z[i],z[j]),1))
    assert late and wraps and opposing
    return dict(late=late, reuse=reuse, sum_wraps=wraps, opposing=opposing)


def real_size():
    book = base.book('FI30')
    for index,cid in enumerate(IDS):
        c = old.cell(cid)
        for i in range(4):
            rule = RULES[(index*4+i) % 6]
            r = rng('finnish',cid,i)
            pi = keyed(c,L.KEYS[index%8]) if i==0 else r.sample(range(30),30)
            first = (30, 0, r.randrange(1,30), 30)[i]
            js = patterns(c, r, book)
            wires = [encode(c, [base.C0[p],66,5][:c.frame], first, pi, rule, seq)
                     for p,seq in enumerate(js)]
            ys = [L.trace(c,w) for w in wires]
            ok, events = old.eyes.split_check_table(c,ys)
            assert ok and [e['t']+c.frame for e in events if e['nvals']>1] == [3,6,10,21,25]
            verify(c,wires,ys,rule,[first]+pi,js)
            yield f'p{cid}_{i}_{rule}', c, rule, wires, ys, first, pi


def joins():
    # W790's two-letter obstruction, adjusted to k[1]=0 or d[1] on fresh cards.
    for cid in IDS:
        c = old.cell(cid)
        for rule in RULES:
            r = rng('bad',cid,rule)
            a,b = r.sample(range(30),2)
            v1,v2 = [c.Q[30][c.C[x]] for x in (a,b)]
            for row in r.sample(range(30),30):
                rows = set(range(30))
                vals = []
                for x in r.sample(range(30),30):
                    v = c.Q[row][c.C[x]]
                    cover = {u for u in rows if c.D[u][v] >= 0}
                    if len(cover)<len(rows):
                        rows = cover
                        vals.append(v)
                    if len(rows)==1:
                        break
                if rows=={row} and len(vals)<=4:
                    break
            assert rows == {row} and len(vals)<=4
            halves = [[[v,z] for z in vals] for v in (v1,v2)]
            for i, ys in enumerate(halves+[halves[0]+halves[1]]):
                wires = [old.sd.enc_sd(c.B, seq, c.frame,[base.C0[p],66,5][:c.frame])
                         for p, seq in enumerate(ys)]
                assert [L.trace(c,w) for w in wires] == ys
                assert len({k[1] for k in tapes(c,wires,rule)[0]}) == 1
                yield f'j{cid}_{rule}_{i}', c, rule, wires, ys, i<2


def main():
    prepare()
    details = {}
    batch = []
    def add(mode,tag,c,rule,w,ys,ok,limit=.25,first=-1,pre=()):
        ks, alt = tapes(c,w,rule)
        pkt = fmt(tag+'_'+mode,c,ys,ks,pre)
        assert pkt == fmt(tag+'_'+mode,c,ys,alt,pre)
        batch.append(((pkt,limit,first),mode,c,rule,w,ys,ok))

    for tag,c,rule,w,ys,first,pi in real_size():
        details[tag] = history(c,w,rule)
        pre = [(j,pi[j]) for j in rng('partial',tag).sample(range(30),20)]
        add('known',tag,c,rule,w,ys,True,first=first,pre=list(enumerate(pi)))
        add('partial',tag,c,rule,w,ys,True,pre=pre)
        add('open',tag,c,rule,w,ys,True,limit=.65)
    for tag,c,rule,w,ys,ok in joins():
        add('half' if ok else 'join',tag,c,rule,w,ys,ok)
    save('histories',details)
    for route in ROUTES:
        start = clock()
        out = []
        for (rec,wit),(_,mode,c,rule,w,ys,ok) in zip(invoke(route,[x[0] for x in batch]),batch):
            assert rec['status'] == ('YES' if ok else 'NO') or (mode=='open' and rec['status']=='CAP'), rec
            if wit:
                verify(c,w,ys,rule,wit)
            out.append(rec)
        cpu = sum(s['sec'] for s in out)
        print(route, cpu, Counter((r['tag'].split('_')[-1],r['status']) for r in out),flush=True)
        assert cpu < 40
        save('practice_'+route,dict(start=start,end=clock(),cpu=cpu,records=out))


if __name__ == '__main__':
    main()
