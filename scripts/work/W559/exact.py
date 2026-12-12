"""Contract forced paths, then order assignments by counts of acyclic prefixes."""
from screen import *
from minimum import determinant
import subprocess

EXE = ROOT/'generated/work_W559/tree'


def collapse(x):
    a = defaultdict(list)
    root = x[-1]
    for u,v in zip(x,x[1:]):
        if u!=root:
            a[u].append(v)
    def climb(u):
        d = 0
        while len(a[u])==1:
            u = a[u][0]
            d+=1
        return u,d
    nodes = sorted(set(x))
    mass = Counter(climb(u)[0] for u in nodes)
    base = sum(climb(u)[1] for u in nodes)
    out = {u:[(v,d+1) for v,d in map(climb,a[u]) if u!=v] for u in mass if u!=root}
    return root,mass,base,out


def order(out):
    # At each step minimize the number of acyclic prefixes of length j-1.
    left = sorted(out)
    arcs = Counter((u,v) for u,edges in out.items() for v,d in edges)
    def count(keys):
        return determinant([[(len(out[u]) if u==v else 0)-arcs[u,v] for v in keys] for u in keys])
    rev = []
    sizes = [count(left)]
    while left:
        k,u = min((count([w for w in left if w!=v]),v) for v in left)
        left.remove(u)
        rev.append(u)
        sizes.append(k)
    return rev[::-1],sizes[::-1]


def encode(seq,mass,cost,out):
    data = [len(seq)-1,cost]
    for u in seq:
        es = out.get(u,[])
        data.extend([mass[u],len(es)])
        for v,d in es:
            data.extend([seq.index(v),d])
    return ' '.join(map(str,data))


def sample_hist(data):
    lines = subprocess.check_output([EXE],input=data,text=True).splitlines()
    return {int(s):int(c) for s,c in map(str.split,lines)}


def one(x,fixture=False):
    root,mass,base,out = collapse(x)
    seq,sizes = order(out)
    seq.append(root)
    info = dict(prefixes=sizes)
    print('prefixes',sizes[-6:],flush=True)
    t = time.monotonic()
    hist = sample_hist(encode(seq,mass,base,out))
    assert sum(hist.values())==sizes[-1]
    if fixture:
        assert hist==exhaustive(x)[1]
    # A third score using only increasing last-occurrence positions.
    last = {v:i for i,v in enumerate(x)}
    d = {root:0}
    for v in sorted(last,key=last.get,reverse=True)[1:]:
        d[v] = 1+d[x[last[v]+1]]
    s = sum(d.values())
    assert (s,len(d)-1)==score(x) and hist[s]
    info.update(seconds=time.monotonic()-t,hist=hist,total=s)
    return info


if __name__=='__main__':
    mode = sys.argv[1]
    if mode=='small':
        for case in json.loads((OUT/'controls.json').read_text())['tiny']:
            one(list(map(int,case['walk'])),True)
    check = json.loads((OUT/'minimum.json').read_text())['packet']
    t = time.monotonic()
    rows = {}
    for name,b in zip(BODY_NAMES,eyes()):
        if (name=='E3')!=(mode=='large'):continue
        row = one(b[24:])
        hist = row['hist']
        target = check[name]
        assert sum(hist.values())==target['trees']
        assert min(hist)==target['minimum'] and hist[min(hist)]==target['optimal_trees']
        if 'histogram' in target:
            assert hist=={int(k):v for k,v in target['histogram'].items()}
        print(name,row['seconds'],len(hist),flush=True)
        rows[name]=row
        (OUT/(mode+'.json')).write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-t))+'\n')
