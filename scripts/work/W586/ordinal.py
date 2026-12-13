"""Audit split-list ordinal purity at fixed openings and variable joins."""
from itertools import combinations
from collections import Counter
import json
from time import perf_counter
from list_test import PANELS,ROOT,OUT,ORDERS,MODES,lines,NOUNS,legal,rng,data,code
from replay import raw,spell


def masks(p):
    rows = json.loads((ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    mask = [set() for _ in p]
    assert len(rows)==18
    for row in rows:
        a,b = [(PANELS.index(j),range(*coords)) for j,coords in zip(row['bodies'],row['coordinates'])]
        for j,s in (a,b):
            mask[j].update(s)
        assert code([p[a[0]][i] for i in a[1]])==code([p[b[0]][i] for i in b[1]])
    assert sum(map(len,mask))==363
    return [s|set(range(24)) for s in mask]


def draw(p,mask,g):
    out = []
    for x,m in zip(p,mask):
        free = [i for i in range(len(x)) if i not in m]
        values = [x[i] for i in free]
        y = bytearray(x)
        while True:
            g.shuffle(values)
            for i,v in zip(free,values):
                y[i]=v
            if legal(y):
                break
        assert Counter(x)==Counter(y) and all(x[i]==y[i] for i in m)
        out.append(bytes(y))
    return out


def evaluate(obs):
    marks = [v for k,v in obs if k.isdigit()]
    pure = len(set(marks))==4 and not set(marks).intersection(v for k,v in obs if not k.isdigit())
    loose = len(set(obs))==len({v for k,v in obs})
    return pure,loose


def audit(obs):
    clash = set()
    for (a,x),(b,y) in combinations(obs,2):
        if a!=b and x==y:
            clash.update((a,b))
    return not any(isinstance(c,int) for c in clash),not clash


def main():
    start = perf_counter()
    p,_ = data()
    q = raw()
    mask = masks(p)
    templates = [(lines(NOUNS,m,o),spell(NOUNS,m,o)) for m in MODES for o in ORDERS]
    stats = {'consecutive':Counter(),'all':Counter()}
    detail = []
    variable = []
    for js in combinations(range(9),4):
        regular = js[3]-js[0]==3
        for a in range(1,14):
            marks = [p[j][a] for j in js]
            distinct = len(set(marks))==4
            assert distinct==all(q[j][a]!=q[k][a] for j,k in combinations(js,2))
            counts = Counter(blocks=1,distinct=int(distinct))
            first = None
            if distinct:
                for t,u in templates:
                    cells = [(j,a+k,c) for j,s in zip(js,t) for k,c in enumerate(s)]
                    other = [(j,a+k,c) for j,s in zip(js,u) for k,c in enumerate(s)]
                    for name,keep in [('prefix',lambda j,k:k<24),('fixed',lambda j,k:k in mask[j]),('eye',lambda j,k:True)]:
                        observed = [(c,p[j][k]) for j,k,c in cells if keep(j,k)]
                        pure,loose = evaluate(observed)
                        assert (pure,loose)==audit([(c,q[j][k]) for j,k,c in other if keep(j,k)])
                        counts[name]+=pure
                        counts[name+'_loose']+=loose
                        if name=='fixed' and pure:
                            free = [(j,k,c) for j,k,c in cells if k not in mask[j]]
                            if free:
                                counts['variable']+=1
                                counts['variable_loose']+=loose
                                variable.append((regular,observed,free))
                    if first is None and not pure:
                        first = next([j,k,js[marks.index(p[j][k])]] for j,k,c in cells if k>a and p[j][k] in marks)
            if regular:
                stats['consecutive'].update(counts)
                detail.append([js[0],a,counts,first])
            stats['all'].update(counts)
    print(stats,len(variable),flush=True)
    simulations = Counter()
    if variable:
        for i in range(999):
            z = draw(p,mask,rng('N',i))
            row = []
            for name in ('consecutive','all'):
                r = stats[name]
                row.extend([r['fixed']-r['variable'],r['fixed_loose']-r['variable_loose']])
            for regular,obs,free in variable:
                pure,loose = evaluate(obs+[(c,z[j][k]) for j,k,c in free])
                if regular:
                    row[0]+=pure
                    row[1]+=loose
                row[2]+=pure
                row[3]+=loose
            simulations[tuple(row)]+=1
    print(len(simulations),simulations.most_common(5))
    (OUT/'ordinal.json').write_text(json.dumps(dict(stats=stats,detail=detail,simulations=list(simulations.items()),
                                                  seconds=perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
