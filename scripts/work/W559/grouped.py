"""First moment on a reduced graph, grouped by the set of visited vertices."""
from functools import lru_cache
from screen import *
from minimum import determinant

def grouped(x,deadline):
    root = x[-1]
    successors = {u:[] for u in set(x)}
    for u,v in zip(x,x[1:]):
        if u!=root:successors[u].append(v)
    nodes = sorted(u for u,vs in successors.items() if len(vs)>1)+[root]
    n = len(nodes)-1
    # Use distinct targets with two coefficients (count, total length).
    def dest(u):
        length = 0
        while len(successors[u])==1:
            length+=1
            u = successors[u][0]
        return nodes.index(u),length
    mass = Counter()
    base = 0
    for u in successors:
        v,d = dest(u)
        mass[v]+=1
        base+=d
    reverse = [defaultdict(lambda:[0,0]) for _ in nodes]
    a = [[0]*n for _ in range(n)]
    outgoing,incoming = [0]*n,[0]*n
    for i,u in enumerate(nodes[:-1]):
        for v in successors[u]:
            j,d = dest(v)
            if i==j: continue
            reverse[j][i][0]+=1
            reverse[j][i][1]+=d+1
            a[i][i]+=1
            if j<n:
                a[i][j]-=1
                outgoing[i]|=1<<j
                incoming[j]|=1<<i
    def bits(s):
        while s:
            low = s&-s
            yield low.bit_length()-1
            s-=low
    @lru_cache(maxsize=200000)
    def det(s):
        # Rows or columns without off-diagonal entries factor exactly.
        if not s:return 1
        for i in bits(s):
            if not outgoing[i]&s or not incoming[i]&s:
                return a[i][i]*det(s^(1<<i))
        keep = list(bits(s))
        return determinant([[a[i][j] for j in keep] for i in keep])
    allbits = (1<<n)-1
    trees = det(allbits)
    layer = {(allbits,n):(1,0)}
    sizes,totals = [],[0]*n
    moment = base*trees
    while layer:
        sizes.append(len(layer))
        print(len(sizes),len(layer),flush=True)
        nxt = {}
        for (free,u),(c,s) in layer.items():
            if u!=n:
                w = det(free)
                totals[u]+=c*w
                moment+=mass[u]*s*w
            for v,(k,d) in reverse[u].items():
                bit = 1<<v
                if not free&bit:continue
                key = free^bit,v
                count,length = nxt.get(key,(0,0))
                nxt[key]=count+c*k,length+s*k+c*d
            if len(nxt)>500000 or time.monotonic()>deadline:
                raise RuntimeError('grouped limit')
        layer = nxt
    assert all(v==trees for v in totals)
    det.cache_clear()
    return dict(count=trees,moment=moment,mean=moment/trees,sizes=sizes)


if __name__=='__main__':
    start = time.monotonic()
    if len(sys.argv)>1:
        row = json.loads((OUT/'large.json').read_text())['rows']['E3']
        assert sum(int(k)*v for k,v in row['hist'].items())==json.loads((OUT/'grouped.json').read_text())['E3']['moment']
        print('E3 moment matches')
        sys.exit()
    for case in json.loads((OUT/'controls.json').read_text())['tiny']:
        row = grouped(list(map(int,case['walk'])),start+1200)
        assert row['moment']==sum(int(j)*v for j,v in case['trees'].items())
    result = {}
    counts = json.loads((OUT/'minimum.json').read_text())['packet']
    for name,b in zip(BODY_NAMES,eyes()):
        if name not in ('W2','E3'):continue
        row = grouped(b[24:],start+1200)
        assert row['count']==counts[name]['trees']
        if name=='W2':
            assert row['moment']==json.loads((OUT/'paths.json').read_text())['panels'][name]['moment']
        result[name]=row
        print(name,row)
    result['seconds']=time.monotonic()-start
    (OUT/'grouped.json').write_text(json.dumps(result,indent=2)+'\n')
