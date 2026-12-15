"""Follow-up 2. Compare simultaneous slot lookups with arbitrary per-pair residues."""
from time import monotonic, process_time
from collections import Counter
from itertools import product
from contextlib import contextmanager
import json
import subprocess
import sys
from model834 import Packet, base, cell, compare, prepare, save, L, OUT, GEN, P, rng, init
from graph import checked, shift, bits
from controls import plant

PERIODS = list(range(2,14))+[27]


@contextmanager
def process(exe="sums"):
    with subprocess.Popen([str(GEN/exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as p:
        try:
            yield p
        finally:
            p.stdin.close()
            assert p.wait() == 0


def solve(p,m,dims,left,right,sec,limit=2000000):
    assert left == {e:bits(v) for e,v in right.items()} and all(left.values())
    nx,ny,nz = dims
    lines = [f'{m} {nx} {ny} {nz} {len(left)} {sec}']
    if p.args[0].endswith(("strong","weighted")):
        lines[0]+=f" {limit}"
    for data in (left, right):
        for key,z in data.items():
            mask = z if data is left else bits(z)
            indices = [str(x+d) for x,d in zip(key,[0,nx,nx+ny])]
            lines.append(' '.join(indices)+f' {mask}')
    p.stdin.write('\n'.join(lines)+'\n')
    p.stdin.flush()
    code,splits,nodes,checked_nodes,routes,used,*xs = p.stdout.readline().split()
    z = dict(status={'-1':'cap','0':'no','1':'yes'}[code],splits=int(splits),
             nodes=int(nodes),replay=int(checked_nodes),routes=int(routes),cpu=float(used))
    if code != '1':
        return z,None
    values = list(map(int,xs))
    assert len(values)==sum(dims) and all(0<=x<m for x in values)
    X,Y,W = values[:nx], values[nx:nx+ny], values[nx+ny:]
    if nz:
        assert all((X[g]+Y[h]+W[i]) % m in s for (g,h,i),s in right.items())
    else:
        assert all((X[g]-Y[h]) % m in s for (g,h),s in right.items())
    return z,(X,Y,W)


def edges(d,k,l,word=None):
    """Two independent index and mask constructions."""
    c = d.c
    m = c.A
    slot = {g:i for i,g in enumerate(c.B)}
    a,b = {},{}
    for panel,t,(g,h),z in d.raw:
        key = (slot[g] % k,slot[h] % k)
        if word:
            z = shift(z, ord(word[t % len(word)])%m, m)
        else:
            key += (t%l,)
        a[key] = a.get(key,(1<<m)-1)&z
    groups = {}
    for i in range(k):
        for card in d.B[i::k]:
            groups[card]=i
    for (panel,t),((g,h),s) in d.rev.items():
        key = (groups[g],groups[h])
        if word:
            code = ord((word*136)[t])
            s = {x for x in range(m) if (x+code)%m in s}
        else:
            key += (t-(t//l)*l,)
        b.setdefault(key,set(range(m))).intersection_update(s)
    assert a == {e:bits(v) for e,v in b.items()}
    return a,b


def test(p,d,k,l,word=None,sec=2,relax=True):
    a,b = edges(d,k,l,word)
    if not all(a.values()):
        return dict(status='edge',empty=sum(not z for z in a.values()))
    c = d.c
    if not word and relax:
        aa = {((g,h),i):z for (g,h,i),z in a.items()}
        bb = {((g,h),i):s for (g,h,i),s in b.items()}
        if k<=13:
            z, proofs = checked(c.A,aa,bb)
        else:
            width = Counter(key for key,i in aa)
            labels = {key:j for j,key in enumerate(sorted(k for k in width if width[k]>1))}
            assert len(labels)+l <= 512
            small = {(labels[key],i):v for (key,i),v in aa.items() if key in labels}
            rev = {(labels[key],i):v for (key,i),v in bb.items() if key in labels}
            z, wit = solve(p,c.A,(len(labels),l,0),small,rev,min(sec,0.5))
            if z['status']=='no':
                z['status']='cycle'
            proofs = []
            if wit:
                x,y,_ = wit
                w = [(-v)%c.A for v in y]
                h = {key:x[label] for key,label in labels.items()}
                for (key,i),s in bb.items():
                    if key not in labels:
                        h[key] = (min(s)-w[i])%c.A
                proofs.append((w,h))
        for proof in proofs:
            if proof is not None:
                w,h = proof
                H = {(x,y):h[c.B.index(x)%k,c.B.index(y)%k] for _,_,(x,y),_ in d.raw}
                d.physical(min(d.reset),w,H,l)
        if z['status']=='cycle':
            return dict(status='cycle',pre=z['splits'],cpu=z.get('cpu',0))
    detail, sol = solve(p,c.A,(k,k,l),a,b,sec)
    if not word and relax:
        detail.update(local=z['status'],pre=z['splits'])
        detail['cpu'] += z.get('cpu',0)
    if sol is not None:
        U,V,W = sol
        if word:
            W = [ord(ch)%c.A for ch in word]
            V = [-x for x in V]
        H = {(g,h):(U[c.B.index(g)%k]+V[c.B.index(h)%k])%c.A for _,_,(g,h),_ in d.raw}
        d.physical(min(d.reset),W,H,len(W))
    return detail


def tiny(p):
    r = rng('sumtiny')
    records = Counter()
    for m in (4,6):
        for nz in (0,2):
            trials = 500
            keys = list(product(range(2),repeat=3 if nz else 2))
            # Every table assignment, kept as one truth-table bit.
            good = [[0]*m for e in keys]
            for i,point in enumerate(product(range(m),repeat=6 if nz else 4)):
                for j,e in enumerate(keys):
                    x,y = point[e[0]],point[e[1]+2]
                    value = x+y+point[e[2]+4] if nz else x-y
                    good[j][value%m] |= 1<<i
            for it in range(trials):
                right = {e:set(r.sample(range(m),r.randint(1,m-1))) for e in keys}
                target = -1
                for j,e in enumerate(keys):
                    target &= sum(good[j][x] for x in right[e])
                left = {e:bits(right[e]) for e in reversed(keys)}
                z,sol = solve(p,m,(2,2,nz),left,right,1)
                assert z['status']!='cap' and (sol is not None)==bool(target)
                records[str(nz)+'_'+z['status']] += 1
                records['branched_no'] += int(z['status']=='no' and z['splits']>0)
            assert solve(p,m,(2,2,nz),left,right,0)[0]['status']=='cap'
    return records


def synthetic(cid,k,l,word=None,tag='slot',single=False):
    c = cell(cid)
    r = rng(tag,cid,k,l,word,single)
    m,f = c.A,c.frame
    X,Y,W = [[r.randrange(m) for _ in range(n)] for n in (k,k,l)]
    if word:
        W = [ord(x)%m for x in word]
    if single:
        assert k==l
        X = W
        Y = [(-1)**(cid//2)*x for x in W]
    B = c.B
    H = {(g,h):(X[i%k]+Y[j%k])%m for i,g in enumerate(B) for j,h in enumerate(B)}
    first = r.randrange(m+1)
    book = base.book(c.lang)
    wires = []
    for p,n in enumerate(P.lengths):
        v = [base.C0[p],66,5][:f]
        g,h = init(c,v),None
        start = r.randrange(len(book)-n)
        for t,ch in enumerate(book[start:start+n+1-f]):
            row = first if not t else (H[g,h]+W[t%len(W)]+c.tape[t]) % m
            deck = [x for x in B if x!=g]
            h,g = g,deck[c.Q[row][c.C[c.alpha.index(ch)]]]
            v.append(g)
        wires.append(v)
    d = Packet(c,wires)
    d.physical(first,W,H,len(W))
    return d


def practice(p):
    rows = []
    for cid in range(48):
        l = PERIODS[cid % len(PERIODS)]
        word = L.KEYS[(cid//2)%8]
        for mode,k,n,s in [('sum',l,l,None),('one',l,l,None),('bridge',83,0,word)]:
            d = synthetic(cid,k,n,s,single=mode=='one')
            z = test(p,d,k,n,s,sec=2)
            assert z['status'] in ('yes','cap')
            rows.append([cid,mode,k,z])
    return rows


def run(p,eyes):
    start,wall = process_time(), monotonic()
    budget = 240 if eyes else 180
    old = json.loads((OUT/'main.json').read_text())
    w,_ = prepare(True)
    rows,summary = [],Counter()
    native=0
    survivors = {(tag,cid) for tag,cid,_ in old['comparisons']}
    survivors.update(('eyes',cid) for cid in P.IDS)
    for tag,wires,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        for cid in range(48):
            if (tag,cid) not in survivors:
                continue
            d = Packet(cell(cid,perm),wires,perm)
            assert d.split_ok and d.reset
            for arg in [*L.KEYS,*PERIODS]:
                s = arg if isinstance(arg,str) else None
                k,l = (83,0) if s else (arg,arg)
                rem = budget-(process_time()-start+native)
                z = test(p,d,k,l,s,min(rem,5 if eyes else 0.1)) if rem>1 else dict(status='skipped')
                native += z.get('cpu',0)
                summary[('fixed_' if s else 'slot_')+z['status']]+=1
                if eyes:
                    rows.append([tag,cid,arg,z])
                else:
                    rows.append([tag,cid,arg,z['status'],z.get('nodes',0),z.get('local')])
        print(tag,summary,round(native+process_time()-start,2),flush=True)
    return dict(rows=rows,summary=summary,cpu=process_time()-start+native,wall=monotonic()-wall)


if __name__=='__main__':
    mode = sys.argv[1]
    wall = monotonic()
    with process() as p:
        if mode=='controls':
            prepare()
            toy=tiny(p)
            print(toy,flush=True)
            data=practice(p)
            print(Counter((z[1],z[-1]['status']) for z in data))
            result=dict(toy=toy,plants=data,wall=monotonic()-wall)
        else:
            result=run(p,mode=='eyes')
    save('slots_'+mode,result)
