"""Read-only replay of compact Eye proofs. Full phase counts require regenerating both runs."""
from collections import defaultdict, Counter
import json
from math import gcd
import sys
import traces as T
from main import palette


def read(name):
    return json.loads((T.OUT/(name+'.json')).read_text())


def setproof(edges, steps):
    """Use ordinary forward set sums on undirected edges. Missing edges are full."""
    full = set(range(82))
    def diff(a,b):
        if a==b:
            return {0}
        if a<b:
            return edges.get((a,b),full)
        return {-d%82 for d in edges.get((b,a),full)}
    for j,(a,b,c) in enumerate(steps):
        if a>c:
            a,c = c,a
        left,right = diff(a,b),diff(b,c)
        new = diff(a,c) & {(x+y)%82 for x in left for y in right}
        assert bool(new) == (j+1<len(steps))
        edges[a,c] = new
    assert steps


def check_tables():
    # Show that the unit interval tests really cover the scaled floor images.
    checks = Counter()
    for n in range(2,38):
        for kind in ('id','spread'):
            m = 82 if kind=='id' or n%2 else 41
            length = n if m==82 else n//2
            factor = 1 if kind=='id' else -length
            for u in range(1,82):
                if gcd(u,82)!=1:
                    continue
                q = factor*pow(u,-1,m)%m
                C = [u*x%82 for x in T.L.colmap(kind,n)]
                assert {x*q%m for x in C}==set(range(length))
                assert min(q,m-q) in range(1,41)
                checks[m]+=1
    print('interval reduction',checks)


def compare(name):
    a,b = (read(name+str(i)) for i in range(2))
    for k in ('stages','decisions','cursors'):
        assert a[k]==b[k]
    assert a['cursors']==2147483646
    rows = a['stages'].values()
    assert all(r==sorted(r,reverse=True) for r in rows)
    print(name,len(rows),'totals',list(map(sum,zip(*rows))), 'cell minima',list(map(min,zip(*rows))),
          'maxima',list(map(max,zip(*rows))),'seconds',a['cpu'],b['cpu'])
    if name=='phase':
        assert not any(a['decisions'].values()) and not any(r[-1] for r in rows)
    elif name=='suffix':
        for key,row in a['stages'].items():
            assert a['decisions'][key].get('UNSAT',0)==row[-1]
        for report in (a,b):
            sizes = list(map(int, report['core_sizes']))
            print('suffix proof edges',min(sizes),max(sizes),'splits',report['splits'])
    else:
        print('survivor decisions',a['decisions'])
        assert Counter(s for s,r in a['decisions'])==Counter({s:r[-1] for s,r in a['stages'].items()})
        assert all(r['status'] in ('empty','edge','cover') for s,r in a['decisions'])


def main(robust):
    wires = T.inputs()
    screen = read('screen')
    assert T.pins()==screen['pins']
    cycles = read('cycles')['cells']
    if robust:
        proofs = read('robust_proofs0')|read('robust_proofs1')
        bounds = read('robust')['cells']
        from robust import hitting, clauses
    runs = [(wires[p][i-1],wires[q][i-1]) for p,q,i,n in T.RUNS]
    assert len(set(sum((list(pair) for pair in runs),[])))==10
    print('copy edges',runs)
    count = 0
    aliases = set()
    literal_signatures = set()
    for conf in T.configs():
        name,st = T.label(conf),conf[1]
        ev = T.trace(conf,wires)[1]
        aliases.add(tuple(tuple(row) for row in ev))
        # Compare actual forward laws at the fixed initial glyph and a
        # common probe predecessor at two later clocks.
        B,fp,_,_,J = T.material(conf,max(map(len,wires))-st)
        for lang,rule in T.CELLS:
            for word in T.WORDS:
                alpha = T.L.keyed(word,lang)
                C = palette(lang,rule)
                symbols = []
                for t,g in enumerate([fp,5,5]):
                    row = [x for x in B if x!=g]
                    shift = ord(word[B.index(g)%len(word)])+ord(word[t])
                    symbols.extend(row[J[t][(C[alpha.index(c)]+shift)%82]] for c in T.L.ALPHA[lang])
                literal_signatures.add((st,tuple(symbols)))
        groups = defaultdict(list)
        for p,row in enumerate(ev):
            for t,(g,z) in enumerate(row):
                groups[g,t+83].append((p,z))
        for lang,rule in T.CELLS:
            key = '/'.join((name,lang,rule))
            C = palette(lang,rule)
            sets = [{d for d in range(82) if (z-d)%82 in C} for z in range(82)]
            impossible = {(a,b):pairs for (a,b),pairs in groups.items()
                          if not set.intersection(*(sets[z] for p,z in pairs))}
            cell = screen['cells'][key]
            assert impossible=={(g,c-st+83):list(map(tuple,pairs)) for g,c,pairs in cell['empty_groups']}
            assert impossible and cell['free']['status']==cell['copies']['status']=='edge'
            proof = cycles[key]
            required = {tuple(sorted(ab)) for a,b,c in proof['path'] for ab in [(a,b),(b,c),(a,c)]}
            edges = {}
            for e in required.intersection(groups):
                zs = {z for p,z in groups[e]}
                if len(zs)==1:
                    edges[e] = sets[zs.pop()]
            assert proof['core']==len(edges)
            setproof(edges,proof['path'])
            count+=1
            if count==1:
                for t in (30,93,69,85):
                    print('example c',st+t,[groups[g,t+83] for g in (21,57)])
            if robust:
                hits,reserve = clauses(ev,C)
                r = bounds[key]
                assert hitting(hits)==r['local'] and r['cycles']==len(proofs[key])
                assert r['bound']==r['local']+r['cycles']
                for coords,steps in proofs[key]:
                    partial,used = {},set()
                    for x in coords:
                        t,p = divmod(x,9)
                        used.add(x)
                        if t:
                            used.add(x-9)
                        g,z = ev[p][t]
                        partial.setdefault((g,t+83),set(range(82))).intersection_update(sets[z])
                    assert reserve.isdisjoint(used)
                    reserve.update(used)
                    setproof(partial,steps)
    assert count==48 and len(aliases)==12
    print('distinct framing and literal codebook probes',len(literal_signatures))
    print('verified',count,'independent reduced proofs')
    if robust:
        for key in ('local','cycles','bound'):
            vals = [v[key] for v in bounds.values()]
            print(key,min(vals),max(vals),sum(vals))
        print(Counter(r['stop'] for r in bounds.values()))


if __name__=='__main__':
    check_tables()
    main('robust' in sys.argv)
    for name in ['phase','joint','suffix']:
        if name in sys.argv:
            compare(name)
