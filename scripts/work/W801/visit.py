"""When each group alone advances its own clock, traces must nest as prefixes."""
from decision import *

def graph(rows,size):
    times = [[[] for _ in range(size)] for _ in rows]
    for r,z in enumerate(rows):
        for i,y in enumerate(z):times[r][y].append(i)
    adj = [set() for _ in range(size)]
    for x,y in it.combinations(range(size),2):
        paths = [[j for j in z if j==x or j==y] for z in rows]
        longest = max(paths,key=len)
        ok = all(v==longest[:len(v)] for v in paths)
        # Reconstruct the binary word by the positions of x alone in
        # the two-way merge. No extraction from a filtered word.
        zeros = ones = 0
        for trace in reversed(times):
            a,b = trace[x],trace[y]
            allbits = (1<<(len(a)+len(b)))-1
            q = i = 0
            for j,u in enumerate(a):
                while i<len(b) and b[i]<u:i+=1
                q |= 1<<(j+i)
            zeros |= q
            ones |= allbits^q
        assert ok==(not zeros&ones)
        if ok:
            adj[x].add(y)
            adj[y].add(x)
    return adj

def bound(adj):
    keep = []
    left = set(range(len(adj)))
    while left:
        x = min(left,key=lambda y:(len(adj[y]&left),y))
        keep.append(x)
        left -= adj[x]|{x}
    assert all(not set(keep)&adj[x] for x in keep)
    return dict(pairs=sum(map(len,adj))//2,lower=len(keep))

def controls():
    st = Counter()
    for rows in it.product([z for h in range(4) for z in it.product(range(3),repeat=h)],repeat=2):
        adj = graph(rows,3)
        for x,y in it.combinations(range(3),2):
            possible = any(all(tuple(v for v in z if v in (x,y))==seq[:sum(v in (x,y) for v in z)]
                               for z in rows) for seq in it.product((x,y),repeat=3))
            assert possible==(y in adj[x])
            st['tiny']+=1
    rand = rng('visit')
    for lang,(alpha,txt) in enumerate(sources()):
        for i in range(24):
            si,f,r,d = settings[(24*lang+i)%36]
            order = tables(si)[d]
            book = books()[lang,b.CHARTS[i%3],(('',)+b.KEYWORDS)[i//3]]
            skip = {x for x in alpha if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                off = rand.randrange(len(txt)-L+1)
                m = txt[off:off+L+1-f]
                count = Counter()
                tape = []
                for x in m:
                    tape.append(order[count[x]])
                    count[x]+=1
                rows.append(spell(m,book,tape,skip))
            adj = graph(rows,n)
            assert all(y in adj[x] for g in pools(book).values() for x,y in it.combinations(g,2))
            assert bound(adj)['lower']<=len(alpha)
            st['plants']+=1
    return st

def run():
    t = time.process_time()
    info = controls()
    data = {}
    for name,group in it.groupby(cases(),lambda v:v[0]):
        out = data[name]={}
        for _,cell,B,msgs,rows in group:
            si,f,r,d = cell
            if d or si==2:continue
            out[label(cell)[:-2]]=bound(graph(rows,n))
        print(name,min(x['lower'] for x in out.values()),max(x['pairs'] for x in out.values()),flush=True)
    save('visit',dict(controls=info,cpu=time.process_time()-t,data=data))
if __name__=='__main__':run()
