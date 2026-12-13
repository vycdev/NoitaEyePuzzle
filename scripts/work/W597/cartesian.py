from screen import *
from math import prod
import subprocess

def solve():
    st=time.perf_counter()
    p=load()
    rows=json.loads((out/'weights.json').read_text())['rows']
    assert prod(sum(r['ways']) for r in rows)<2**128
    choices=[]
    universe=[]
    for r in rows:
        seq=p[r['j']][r['l']:r['h']]
        opts=[]
        for m in r['masks']:
            arcs=set()
            for h in range(len(seq)-1):
                pair=tuple(seq[h:h+2])
                arcs.add(pair[::-1] if m&(1<<h) else pair)
            opts.append(arcs)
        choices.append(opts)
        universe.append(set.union(*opts))
    support=defaultdict(set)
    successors=defaultdict(set)
    for i,edges in enumerate(universe):
        for x,y in edges:
            support[x,y].add(i)
            successors[x].add(y)
    for e,rs in support.items():
        if len(rs)>1:assert all(e in option for i in rs for option in choices[i])
    triples=[]
    selected=0
    for a,b in sorted(support):
        if a>=b:continue
        for c in sorted(successors[b]):
            if c<=a or (c,a) not in support:continue
            cycle=[(a,b),(b,c),(c,a)]
            if any(len({rows[i]['j'] for i in t})==3 for t in product(*(support[e] for e in cycle))):
                selected|=1<<len(triples)
            triples.append(cycle)
    assert len(triples)<=192
    def chunks(v):
        return ' '.join(str(v>>k&((1<<64)-1)) for k in (0,64,128))
    groups=[]
    for i,options in enumerate(choices):
        other=set.union(*(edges for j,edges in enumerate(universe) if i!=j))
        sig=Counter()
        for option,w in zip(options,rows[i]['ways']):
            present=other|option
            s=sum(1<<j for j,(x,y,z) in enumerate(triples) if x in present and y in present and z in present)
            sig[s]+=w
        assert sum(sig.values())<2**64
        groups.append(sig)
    lines=[chunks(selected),str(len(groups))]
    for sig in sorted(groups,key=len):
        lines.append(str(len(sig)))
        lines.extend(f'{chunks(k)} {w}' for k,w in sorted(sig.items()))
    sizes=list(map(len,groups))
    print(len(triples),sizes,prod(sizes),flush=True)
    raw=subprocess.run(['generated/work_W597/cartesian'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    cells=[list(map(int,r.split())) for r in raw.stdout.splitlines()]
    orig=json.loads((out/'exact.json').read_text())
    assert cells==[[a,b,c] for (a,b),c in orig['distribution']]
    z=dict(cycles=len(triples),eligible=bin(selected).count('1'),signatures=sizes,states=prod(sizes),
           cells=len(cells),mass=sum(r[2] for r in cells),seconds=time.perf_counter()-st)
    (out/'cartesian.json').write_text(json.dumps(z)+'\n')
    print(z)
if __name__=='__main__':solve()
