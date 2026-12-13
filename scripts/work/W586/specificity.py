"""Evaluate gapped single-panel compatibility by anchoring before choosing spelling."""
from collections import defaultdict,Counter
from itertools import permutations,product,groupby
import json
from time import perf_counter
from list_test import data,code,NOUNS,OUT,words,rng,shuffle,plant
from signs import other
from replay import raw


def pattern(one,bits,nouns):
    lines = []
    for r,prep in enumerate(('IN','IN','ON','UNDER')):
        text = str(r)+('','ONE','@')[one]
        text += ('!','$','%')[max(0,r-1)] if bits&(1<<max(0,r-1)) else prep
        text += '#' if bits&8 else 'THE'
        text += '~^{}'[r] if bits&(16<<r) else nouns[r]
        lines.append(''.join(c.lower() if i%2 else c for c,g in groupby(text) for i,_ in enumerate(g)))
    return lines


def predicted(t,bits):
    lengths = [0 if bits&(16<<i) else len(s) for i,s in enumerate(NOUNS)]
    external = []
    for i,(s,n) in enumerate(zip(t,lengths)):
        outside = set(''.join(t[:i]+t[i+1:])+s[:len(s)-n])
        external.append(sum(c in outside for c in s[len(s)-n:]))
    return lengths,external


def prepare():
    groups = defaultdict(list)
    for o,b in product(range(3),range(256)):
        t = pattern(o,b,NOUNS)
        u,a = other(o,b,range(4))
        assert code(''.join(t))==code(sum(u,[]))
        groups[tuple(zip(a,map(len,t)))].append((o,b))
    return groups


def candidates(p,groups):
    rows = []
    for j,x in enumerate(p):
        loc = defaultdict(list)
        for k in range(3,len(x)-1):
            loc[x[k]].append(k)
        for pos in loc.values():
            if len(pos)<4:
                continue
            for a,b in permutations(pos,2):
                if x[a-1]!=x[b-1]:
                    continue
                for c,d in permutations([v for v in pos if v!=a and v!=b],2):
                    anchors = a,b,c,d
                    order = sorted(range(4),key=anchors.__getitem__)
                    for shape,keys in groups.items():
                        spans = []
                        end = 1
                        for i in order:
                            h,n = shape[i]
                            s = anchors[i]-h
                            if s<end or s+n>len(x):
                                break
                            end = s+n
                            spans.append((i,j,s,end))
                        else:
                            cells = tuple(v[1:] for v in sorted(spans))
                            z = b''.join(x[l:r] for _,l,r in cells)
                            for o,bits in keys:
                                rows.append((o,bits,cells,code(z)))
    return rows


def matches(rows,w,detail=False):
    found = []
    table = {}
    for o,b,cells,sig in rows:
        if (o,b) not in table:
            t = pattern(o,b,w)
            table[o,b] = code(''.join(t)),t
        c,t = table[o,b]
        if sig==c:
            lengths,external = predicted(t,b)
            found.append([o,b,0,cells,lengths,external])
    return found


def independent(p,w,force=None):
    # Independent first-IN/second-IN placement, then all occurrences
    # of the other articles with explicit pair comparisons.
    out = []
    for o,b in product(range(3),range(256)):
        if force is not None and (o,b)!=force:
            continue
        alt,a = other(o,b,range(4))
        for i,s in enumerate(alt):
            if not b&(16<<i):
                prefix = [c for c,k in s[:-len(w[i])]]
                alt[i] = [(c,k%2) for c,g in groupby(prefix+list(w[i])) for k,_ in enumerate(g)]
        t = sum(alt,[])
        for j,x in enumerate(p):
            first = defaultdict(list)
            for s in range(1,len(x)-len(alt[0])+1):
                first[x[s+a[0]-1:s+a[0]+1]].append(s)
            for r in range(1,len(x)-len(alt[1])+1):
                for s in first.get(x[r+a[1]-1:r+a[1]+1],()):
                    if not (r+len(alt[1])<=s or s+len(alt[0])<=r):
                        continue
                    mark = x[r+a[1]]
                    options = [[v for v in range(1,len(x)-len(alt[i])+1) if x[v+a[i]]==mark] for i in (2,3)]
                    for u,v in product(*options):
                        cells = tuple((j,k,k+len(line)) for k,line in zip((s,r,u,v),alt))
                        z = sorted(cells)
                        if any(h[2]>l[1] for h,l in zip(z,z[1:])):
                            continue
                        y = b''.join(x[l:h] for _,l,h in cells)
                        if all((t[k]==t[i])==(y[k]==y[i]) for k in range(len(t)) for i in range(k)):
                            out.append((o,b,cells))
    return sorted(out)


def reduced(rows):
    return sorted((o,b,cells) for o,b,_,cells,_,_ in rows)


def score(rows):
    return len(rows),max((sum(row[5]) for row in rows),default=0)


def main():
    start = perf_counter()
    p,_ = data()
    groups = prepare()
    for i in range(24):
        # Synthetic contiguous placements are a subset of gapped rows.
        q,_,key = plant(p,i)
        if key[2]:
            continue
        force = key[0][0],8*key[0][1]
        hits = [r for r in matches(candidates(q,groups),NOUNS) if tuple(r[:2])==force]
        assert hits and reduced(hits)==independent(q,NOUNS,force)
    pool = candidates(p,groups)
    obs = matches(pool,NOUNS)
    prior = json.loads((OUT/'unpack.json').read_text())
    assert len(pool)==prior['stats'][0]['anchors']
    assert json.loads(json.dumps(sorted(row[:4] for row in obs)))==sorted(prior['hits'])
    assert reduced(obs)==independent(raw(),NOUNS)
    print(score(obs),Counter(tuple(x[5]) for x in obs),flush=True)
    stats = {}
    for arm in ['N1','text']:
        vals = []
        for i in range(999):
            q,w = (shuffle(p,rng(arm,i)),NOUNS) if arm=='N1' else (p,words(i))
            out = matches(candidates(q,groups) if arm=='N1' else pool,w)
            if i in (0,1,998):
                assert reduced(out)==independent(q,w)
            vals.append(score(out))
        stats[arm] = [dict(tail=(1+sum(v[k]>=base for v in vals))/1000,hist=Counter(v[k] for v in vals)) for k,base in enumerate(score(obs))]
        print(arm,[a['tail'] for a in stats[arm]],flush=True)
    (OUT/'specificity.json').write_text(json.dumps(dict(hits=obs,null=stats,seconds=perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
