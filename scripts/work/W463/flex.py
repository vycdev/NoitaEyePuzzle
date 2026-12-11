"""Alternative projection via dependencies among nuisance columns."""
from clocks import *
from pathlib import Path


def occurrence_system(ids,p=1,clock=True,slope=False):
    # Build by window order and clock offsets, using separate names.
    rows = []
    columns = {}
    keep = {coords[k]:k for k in ids}
    for w in ws:
        i,j = w['bodies']
        s,t = w['starts']
        for pos in range(w['width']):
            e = ((i,s+pos),(j,t+pos))
            if e not in keep:
                continue
            keys = [('window',w['window'],pos%p)]
            if clock:
                keys.extend([('tick',s+pos),('tick',t+pos)])
            if slope:
                keys.extend(('slope',h) for h,k in e if k%2)
            aux = 0
            for key in keys:
                aux ^= 1<<columns.setdefault(key,len(columns))
            rows.append((keep[e],w['window'],aux))
    return rows


def dependencies(rows):
    basis = {}
    for h,(_,_,v) in enumerate(rows):
        track = 1<<h
        while v:
            flag = v&-v
            if flag not in basis:
                basis[flag] = v,track
                break
            x,y = basis[flag]
            v ^= x
            track ^= y
        else:
            yield track


def offsets(dep):
    while dep:
        yield (dep&-dep).bit_length()-1
        dep &= dep-1


def project_rows(rows,deps,g):
    label = [(1<<g[coords[k][0]])^(1<<g[coords[k][1]]) for k,w,x in rows]
    basis = {}
    for dep in deps:
        y = reduce(xor,(label[i] for i in offsets(dep)),0)
        while y:
            low = y&-y
            if low not in basis:
                basis[low] = y,dep
                break
            r,t = basis[low]
            y ^= r
            dep ^= t
    return basis


def possible(basis,labels):
    # Free columns taken in opposite order to clocks.py
    free = [j for j in sorted(labels) if (1<<j) not in basis]
    units = []
    for j in free:
        val = 1<<j
        for key in sorted(basis,reverse=True):
            if bits(val&basis[key][0])%2:
                val |= key
        units.append(val)
    return units


def random_balance(units,labels):
    rng = Random(46306)
    for _ in range(1024):
        x = reduce(xor,(z for z in units if rng.randrange(2)),0)
        if len(labels)-42<=bits(x)<=41:
            return [j for j in sorted(labels) if x>>j&1]
    return None


def census_small(units,labels):
    if len(units)>20:
        return None
    vals = [0]
    for v in units:
        vals.extend([x^v for x in vals])
    n = sum(len(labels)-42<=bits(x)<=42 for x in vals)
    assert n%2==0
    return n//2


def check_fixed(rows,ones,g=glyph):
    basis = {}
    for k,w,r in rows:
        a,b = coords[k]
        v = (r<<1)|int((g[a] in ones)!=(g[b] in ones))
        while v:
            j = v.bit_length()
            assert j>1
            if j not in basis:
                basis[j] = v
                break
            v ^= basis[j]


def chains(rows,basis):
    certs = {}
    root = min(all_labels)
    for j in sorted(all_labels-{root}):
        v = (1<<root)|(1<<j)
        trace = 0
        while v:
            x,y = basis[v&-v]
            v ^= x
            trace ^= y
        chosen = [rows[i] for i in offsets(trace)]
        assert reduce(xor,(r for k,w,r in chosen),0)==0
        assert reduce(xor,((1<<glyph[coords[k][0]])^(1<<glyph[coords[k][1]]) for k,w,r in chosen),0)==(1<<root)|(1<<j)
        certs[j] = [(k,w) for k,w,r in chosen]
    return dict(root=root,proofs=certs)


def draws():
    rng = Random(46304)
    strata = defaultdict(list)
    for i in all_bodies:
        counts = Counter(glyph[p] for p in sites if p[0]==i)
        for v in sorted(counts):
            strata[i,counts[v]].append(v)
    accepted = 0
    while accepted<399:
        g = glyph.copy()
        for (i,n),labels in strata.items():
            dest = dict(zip(labels,rng.sample(labels,len(labels))))
            for p in sites:
                if p[0]==i and glyph[p] in dest:
                    g[p] = dest[glyph[p]]
        if any(g[i,t]==g.get((i,t+1)) for i,t in g):
            continue
        accepted+=1
        yield g


def compare():
    refs = json.loads((out/'clocks.json').read_text())
    summary = {}
    null = list(draws())
    assert Counter(str(len({tuple(sorted((g[a],g[b]))) for a,b in coords})) for g in null)==json.loads((out/'conditional.json').read_text())['hist']['distinct']
    for p in range(1,26):
        rows = occurrence_system(range(246),p)
        deps = list(dependencies(rows))
        basis = project_rows(rows,deps,glyph)
        units = possible(basis,all_labels)
        r = refs[str(p)]
        assert len(units)==r['dim']
        if p==2:
            (out/'chains.json').write_text(json.dumps(chains(rows,basis),separators=(',',':'))+'\n')
        ones = r['ones'] if r['balanced'] is not None else random_balance(units,all_labels)
        if ones is not None:
            assert 36<=len(set(ones))<=41 and set(ones)<=all_labels
            check_fixed(rows,ones)
        count = census_small(units,all_labels)
        if count is not None:
            assert bool(count)==(ones is not None)
        summary[p] = dict(ones=ones,balanced_orbits=count)
        if p<=5:
            dims,counts = Counter(),Counter()
            for g in null:
                U = possible(project_rows(rows,deps,g),all_labels)
                dims[len(U)]+=1
                counts[census_small(U,all_labels)]+=1
            summary[p].update(dims=dims,orbits=counts)
            print(p,count,dims,counts.get(0,0),counts.get(None,0),flush=True)
    assert all(v['ones'] is not None for k,v in summary.items() if k>=5)
    (out/'flex.json').write_text(json.dumps(summary,indent=1)+'\n')

if __name__=='__main__':
    compare()
