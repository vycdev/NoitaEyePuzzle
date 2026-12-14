"""Boolean feasibility only. All edges entering a window are relaxed."""
from functools import lru_cache
from itertools import permutations, product
from test import physical, menu, A, B, replay, OUT, BULK, load_books
import random, hashlib, subprocess, json, time
from collections import Counter

class Cap(Exception):
    pass

def rows(row):
    return [(sorted(row)[2],)*5]+sorted(set(permutations(row)))

def edges(a,b,s,y):
    # Consolidate coefficients of coincident taps.
    for i,z in enumerate(y):
        p,q=i-a[i%5]-1,i-b[i%5]-1
        if min(p,q)<0:
            continue
        if p!=q:
            yield (i,p,q),(1,1,s),z
        elif s==1:
            yield (i,p),(1,2),z
        else:
            yield (i,),(1,),z

@lru_cache(None)
def relation(coef,z,w):
    # Bit j encodes the jth satisfying tuple.
    masks=[[0]*w for _ in coef]
    j=0
    for rest in product(range(w),repeat=len(coef)-1):
        a=(z-sum(v*c for v,c in zip(rest,coef[1:])))%83
        if a<w:
            for i,v in enumerate((a,)+rest):
                masks[i][v]|=1<<j
            j+=1
    return masks,(1<<j)-1

def by_tuples(case):
    a,b,s,y,w=case
    active={}
    links=[[] for _ in y]
    scopes=[]
    for j,(vs,co,z) in enumerate(edges(a,b,s,y)):
        masks,active[j]=relation(co,z,w)
        scopes.append(vs)
        for v,m in zip(vs,masks):
            links[v].append((j,m))
    touched={i for i,l in enumerate(links) if l}
    nodes=0
    def dfs(state,pending):
        nonlocal nodes
        nodes+=1
        if nodes>100000:
            raise Cap
        while pending:
            i=pending.pop()
            available=[k for k in range(w) if all(state[j]&m[k] for j,m in links[i])]
            if not available:
                return False
            for j,m in links[i]:
                new=0
                for k in available:
                    new|=m[k]
                new &= state[j]
                if state[j]!=new:
                    state[j]=new
                    pending.update(scopes[j])
        best=w+1
        pick=None
        for i in sorted(touched):
            j,m=links[i][0]
            vals=[k for k in range(w) if m[k]&state[j]]
            if 1<len(vals)<best:
                best=len(vals)
                pick=i,vals
        if pick is None:
            return True
        i,vals=pick
        for k in vals:
            trial=state.copy()
            queue=set()
            for j,m in links[i]:
                trial[j]&=m[k]
                queue.update(scopes[j])
            if dfs(trial,queue):
                return True
        return False
    try:
        return dfs(active,touched.copy()),nodes
    except Cap:
        return None,nodes

def by_values(case):
    # Independent equation enumeration. Sweep in reverse chronological order.
    a,b,s,y,w=case
    eq=[(i,i-1-a[i%5],i-1-b[i%5]) for i in reversed(range(len(y)))
        if i>max(a[i%5],b[i%5])]
    used=sorted({v for e in eq for v in e},reverse=True)
    nodes=0
    def dfs(d):
        nonlocal nodes
        nodes+=1
        if nodes>100000:
            raise Cap
        changed=True
        while changed:
            changed=False
            for i,j,k in eq:
                sa,sb,sc=set(),set(),set()
                for b0 in d[j]:
                    for c0 in (d[k] if j!=k else (b0,)):
                        v=(y[i]-b0-s*c0)%83
                        if v in d[i]:
                            sa.add(v)
                            sb.add(b0)
                            sc.add(c0)
                if not sa:
                    return False
                if sa!=d[i] or sb!=d[j] or sc!=d[k]:
                    d[i],d[j],d[k]=sa,sb,sc
                    changed=True
        idx=min((i for i in used if len(d[i])>1),key=lambda i:len(d[i]),default=None)
        if idx is None:
            return True
        for v in sorted(d[idx],reverse=True):
            copy=d.copy()
            copy[idx]={v}
            if dfs(copy):
                return True
        return False
    try:
        return dfs([set(range(w)) for _ in y]),nodes
    except Cap:
        return None,nodes

def controls():
    rng=random.Random(int(hashlib.sha256(b'W644|local|1').hexdigest(),16))
    counts=Counter()
    for _ in range(250):
        n=rng.randrange(3,8)
        a,b=([rng.randrange(3) for i in range(5)] for j in range(2))
        s=rng.choice([-1,1])
        y=[rng.randrange(-2,6)%83 for i in range(n)]
        w=3
        truth=any(all(i<=max(a[i%5],b[i%5]) or
                      (x[i]+x[i-a[i%5]-1]+s*x[i-b[i%5]-1])%83==y[i]
                      for i in range(n)) for x in product(range(w),repeat=n))
        case=a,b,s,y,w
        assert by_values(case)[0]==by_tuples(case)[0]==truth
        counts[str(truth)]+=1
    for book in load_books().values():
        for name,(u,v,s,h) in menu():
            if h=='x':
                y=replay(book[1][10:40],name,False)
                case=u,v,s,y,30
                assert by_tuples(case)[0] and by_values(case)[0]
                counts['K']+=1
    return counts

def candidates():
    pkt,_,_=physical()
    table=(BULK/'table.txt').read_text().splitlines()
    cases=[]
    lines=[]
    for j,(a,b,mode) in enumerate(product(rows(A),rows(B),range(3))):
        if mode==2:
            a,b=b,a
        s=-1 if mode else 1
        for i,l in enumerate(list(map(int,table[j].split()))[1::4]):
            if l<30:continue
            for start in range(len(pkt[i])-29):
                u,v=(r[start%5:]+r[:start%5] for r in (a,b))
                y=pkt[i][start:start+30]
                cases.append((j,i,start,(u,v,s,y,30)))
                lines.append(' '.join(map(str,[30,30,s,*u,*v,*y])))
    out=subprocess.check_output([BULK/'bound','filter'],input='\n'.join(lines),text=True)
    assert len(out.splitlines())==len(cases)
    keep=[c for c,r in zip(cases,out.splitlines()) if r.split()[1]=='30']
    assert len({c[:2] for c in keep})==773
    return keep

def main():
    start=time.monotonic()
    ctrl=controls()
    print(ctrl,flush=True)
    cases=candidates()
    counts=Counter()
    possible=set()
    yes=set()
    peaks=[0,0]
    for j,i,t,case in cases:
        x,n=by_tuples(case)
        y,m=by_values(case)
        peaks=[max(peaks[0],n),max(peaks[1],m)]
        counts[str((x,y))]+=1
        if None not in (x,y):
            assert x==y
        if x or y or None in (x,y):
            possible.add((j,i))
        if x and y:
            yes.add((j,i))
    def distribution(pairs):
        return Counter(Counter(j for j,i in pairs).values())
    result=dict(controls=ctrl,windows=len(cases),counts=counts,max_nodes=peaks,
                yes=distribution(yes),possible=distribution(possible),
                seconds=time.monotonic()-start)
    print(result)
    (OUT/'local.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    main()
