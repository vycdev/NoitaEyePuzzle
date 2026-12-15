"""Recheck unresolved three-panel bounds under permanent policies."""
from decision import *
import subsets
from weights import cert
import weighted
import resource
import subprocess

def recheck(z,cell,known=None):
    si,f,r,d = cell
    order,pos = tables(si)[d],tables(si)[1-d]
    support = sorted(set(it.chain(*z)))
    sz = len(support)
    names = {x:i for i,x in enumerate(support)}
    rows = [[names[y] for y in row] for row in z]
    p = [[q[y] for y in support] for q in pos]
    o = [[names[y] for y in q if y in names] for q in order]
    graph = relation(rows,p,sz)
    edges,events = independent(rows,o,sz)
    assert graph==[mask(e) for e in edges]
    if known is not None:
        for x,g in pools(known[0]).items():
            reduced = mask(names[y] for y in g if y in names)
            if reduced:
                a = legality(rows,p,reduced)
                assert a==scan(events,reduced) and a&(2 if x in known[1] else 1)
    groups = {}
    for g in cliques(graph):
        if len(groups)>=100000:return dict(cap=True)
        groups[g]=legality(rows,p,g)
    assert {g:scan(events,g) for g in level_sets(edges)}==groups
    legal = [g for g,v in groups.items() if v]
    pairs = {e for g in legal for e in it.combinations(members(g),2)}
    triples = {h for g in legal for h in it.combinations(members(g),3)}
    w = cert(pairs,triples,sz)
    assert all(sum(w[y] for y in members(g))<=2 for g in legal)
    adj = [set() for _ in range(sz)]
    for x,y in pairs:
        adj[x].add(y)
        adj[y].add(x)
    best = 0
    for sign in (-1,1):
        left = set(range(sz))
        independent_set = []
        while left:
            x = min(left,key=lambda y:(len(left&adj[y]),sign*y))
            left -= adj[x]|{x}
            independent_set.append(x)
        assert all(len(set(independent_set)&set(members(g)))<=1 for g in legal)
        best = max(best,len(independent_set))
    lower = max(best,(sum(w)+1)//2)
    rec = dict(ranks=sz,cliques=len(groups),legal=len(legal),independent=best,lower=lower)
    if known:
        assert lower<=len(set(known[0]))
    elif lower<=37:
        sol,meta = weighted.solve(legal,w,37,100000)
        rec['cover'] = meta
        if sol:replay(rows,o,*as_book(sz,sol,groups))
    return rec

def controls():
    rand = rng('three')
    st = Counter()
    for lang,(alpha,txt) in enumerate(sources()):
        for i in range(24):
            cell = settings[(24*lang+i)%36]
            si,f,r,d = cell
            book = books()[lang,b.CHARTS[i%3],(('',)+b.KEYWORDS)[i//3]]
            skip = {x for x in alpha if rand.getrandbits(1)}
            z = []
            for L in rand.sample(lengths,3):
                off = rand.randrange(len(txt)-L+1)
                z.append(spell(txt[off:off+L+1-f],book,tables(si)[d],skip))
            # Verify projection at planted groups. All-clique feasibility
            # is only needed on unresolved negative packets.
            seen = set(it.chain(*z))
            for x,g in pools(book).items():
                rem = mask(y for y in g if y in seen)
                if rem:
                    h = legality(z,tables(si)[1-d],rem)
                    assert h&(2 if x in skip else 1)
                    st['tested']+=1
                st['dropped']+=len(set(g)-seen)
            st['plants']+=1
    return st

def run():
    t = time.monotonic()
    info = controls()
    ref = json.loads((OUT/'subsets.json').read_text())['data']
    data = {}
    with subprocess.Popen([str(GEN/'subsets')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for name,group in it.groupby(cases(),lambda v:v[0]):
            sub = data[name]={}
            for _,cell,B,msgs,rows in group:
                key = label(cell)
                if ref[name]['minima'][key][2]>37:continue
                prefix,bs = subsets.check(proc,rows,cell)
                assert min(x for i,x in enumerate(bs,1) if pop(i)==3)==ref[name]['minima'][key][2]
                for i,x in enumerate(bs,1):
                    if pop(i)==3 and x<=37:
                        sub[f'{key}/{i}'] = recheck([rows[j] for j in members(i)],cell)
            print(name,len(sub),min(v.get('lower',0) for v in sub.values()),
                  sum('cap' in v for v in sub.values()),sum('cover' in v for v in sub.values()),flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    save('three',dict(controls=info,data=data,wall=time.monotonic()-t,cpu=time.process_time(),
                      child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':run()
