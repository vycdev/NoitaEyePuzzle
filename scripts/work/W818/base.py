"""Public geometry, two explicit slot closures and witness replay."""
from collections import defaultdict, Counter, deque
from functools import lru_cache
import itertools as it
import json
from pathlib import Path
import random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W800'))
import common as c
import joint as j
import controls as old

OUT=Path('results/work/W818')
TMP=Path('generated/work_W818')
c.TMP=TMP
w=c.w
CELLS=c.CELLS
ROUTES=c.ROUTES
N=160

def rng(*args):
    return random.Random('818/'+'/'.join(map(str,args)))

def save(name, value):
    data=(json.dumps(value,separators=(',',':'))+'\n').encode()
    assert len(data)<2**20
    (OUT/(name+'.json')).write_bytes(data)

def controls(rows):
    for i in range(8):
        f=rng('labels',i).sample(range(83),83)
        yield 'labels'+str(i),[[r[0]]+[f[x] for x in r[1:]] for r in rows],w.DECKS
    for i in range(8):
        h=rng('heads',i).sample(range(74),74)+list(range(74,83))
        yield 'heads'+str(i),rows,{k:[a[i] for i in h] for k,a in w.DECKS.items()}

def edges(frame):
    # Rebuild from window coordinates and pairwise opening depths, not the edge list.
    trim={(p*N+a+1+d,q*N+b+1+d) for p,a,q,b,m in w.TIES['trim_windows'] for d in range(m)}
    pre={(p*N+t,q*N+t) for p,q,n in w.TIES['opening_pairs'] for t in range(1,n+1)}
    assert trim==set(j.EDGES) and pre==set(j.PREFIX)
    return sorted((i-frame,k-frame) for i,k in trim|pre if i%N>=frame and k%N>=frame)

def transitive(E):
    roots={}
    def find(i):
        while i!=roots.setdefault(i,i):
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    for i,k in E:
        a,b=find(i),find(k)
        roots[max(a,b)]=min(a,b)
    groups=defaultdict(list)
    for i in sorted(roots):groups[find(i)].append(i)
    return {p for g in groups.values() for p in it.combinations(g,2)}

@lru_cache(None)
def geometry(frame):
    E=edges(frame)
    P=transitive(E)
    assert P==set(j.close(j.components(E)))
    spans=j.implied(E)
    assert {(a+t,b+t) for a,b,n in spans for t in range(n)}==P
    late=[(i//N,i%N,k//N,k%N,n) for i,k,n in spans if i%N+frame>=33]
    assert sum(x[-1] for x in late)==333 and len(late)==20
    prefix=[(p,q,n+1-frame) for p,q,n in w.TIES['opening_pairs'] if n>=frame]
    assert sorted((i//N,k//N,n) for i,k,n in spans if i%N==k%N==0)==prefix
    return E,P,late

def runs(frame,period):
    return [s for s in geometry(frame)[2] if (s[1]-s[3])%period==0]

def flatten(z):
    return {p*N+t:x for p,row in enumerate(z) for t,x in enumerate(row)}

def merge(z,labels,period,n,holes):
    # Union of (boundary,card) sets with one card per boundary.
    V=flatten(z)
    seen={}
    pending=[]
    for i,g in V.items():
        if i not in labels:continue
        tag=(labels[i],i%2 if i in holes else i%period)
        if tag in seen:pending.append(((i,g),seen[tag]))
        else:seen[tag]=(i,g)
    pending.extend(((0,g),(p*N,g)) for p in range(1,len(z)) for g in range(n))
    parts={}
    fwd=back=0
    while pending:
        a,b=pending.pop()
        A=parts.setdefault(a,{a[0]:a[1]})
        B=parts.setdefault(b,{b[0]:b[1]})
        if A is B:continue
        if len(B)>len(A):A,B=B,A
        if any(k in A for k in B):return None
        for i,x in A.items():
            for k,y in B.items():
                assert (i-k)%period==0
                if i in labels and labels[i]==labels.get(k):
                    pending.append(((i+1,x),(k+1,y)))
                    fwd+=1
                if i-1 in labels and labels[i-1]==labels.get(k-1):
                    pending.append(((i-1,x),(k-1,y)))
                    back+=1
        for k,y in B.items():parts[k,y]=A
        A.update(B)
    return parts,fwd,back

def paths(z,pairs,period,n,holes):
    # Explicit graph saturation, no disjoint sets or common-prefix shortcut.
    wait=deque()
    for i,k in sorted(pairs):
        if (i%N-k%N)%period==0 and not ((i-k)%2 and (i in holes or k in holes)):
            wait.append((i*n+z[i//N][i%N],k*n+z[k//N][k%N]))
    for a,b in it.combinations(range(len(z)),2):
        wait.extend((n*a*N+x,n*b*N+x) for x in range(n))
    links=defaultdict(set)
    while wait:
        u,v=wait.popleft()
        if u==v or u in links[v]:continue
        if u>v:u,v=v,u
        i,k=u//n,v//n
        if i==k:return None
        assert (i%N-k%N)%period==0
        for a in links[u]:wait.append((v,a))
        for a in links[v]:wait.append((u,a))
        links[u].add(v)
        links[v].add(u)
        if (i,k) in pairs:wait.append((u+n,v+n))
        if (i-1,k-1) in pairs:wait.append((u-n,v-n))
    return links

def check_slots(z,E,period=2,n=83,holes=frozenset(),inspect=None):
    assert N%period==0 and all(len(r)<N for r in z)
    labels=j.components(E)
    P=transitive(E)
    a=merge(z,labels,period,n,holes)
    b=paths(z,P,period,n,holes)
    assert (a is None)==(b is None)
    if a is None:return None
    parts,fwd,back=a
    assert len(parts)==len(b)
    for (i,x),part in parts.items():
        u=i*n+x
        assert b[u]=={k*n+y for k,y in part.items() if k!=i}
    if inspect is not None:inspect(parts,b,labels)
    return dict(pairs=sum(map(len,b.values()))//2,vertices=len(parts),forward=fwd,backward=back)

def bar(rows,B,frame):
    return B[0] if frame==1 else rows[0][2]

def check_prefix(rows,frame):
    assert w.openings(rows,frame)==w.TIES['opening_pairs']
    # At c3 some pairs already differed at c3. All comparisons before c3
    # are external. Equal histories imply equal internal and printed cards.
    for i,k in geometry(frame)[1]:
        if i%N+frame<33:
            assert i%N==k%N and rows[i//N][frame+i%N]==rows[k//N][frame+k%N]

def undo(rows,cell,tr):
    stop,frame,inv=cell
    g=c.body(rows,frame)
    Q=c.masks(stop,inv,len(tr))
    # Reconstruct from the seed by a second draw implementation.
    assert Q==c.generic(stop,inv,len(tr),83,82)
    z=[[Q[s].index(x) for x,s in zip(r,tr)] for r in g]
    assert [r[:frame]+[Q[s][x] for x,s in zip(v,tr)] for r,v in zip(rows,z)]==rows
    return z

def replay(rows,decks,cell,tr,period,expected=None,maximum=16,minimum=2):
    stop,frame,inv=cell
    g=c.body(rows,frame)
    B=decks[stop]
    blocked=bar(rows,B,frame)
    c.check_path(tr,max(map(len,g)),maximum,minimum)
    z=undo(rows,cell,tr)
    if expected is not None:assert expected==z
    ranges=runs(frame,period)
    assert not c.failures(z,blocked)
    review=c.replay(rows,decks,cell,tr,z,maximum,minimum,ranges=ranges)
    # c.replay assumes literal 5 for c3. The actual retained bar was checked above.
    assert not review['failed']
    check_prefix(rows,frame)
    stats=check_slots(z,geometry(frame)[0],period)
    if stats is None:return None
    for route in ROUTES:
        m,got=c.solve(route,g,ranges,stop,inv,blocked,maximum,minimum,fixed=tr)
        assert m['status']==1 and got==tr
    return dict(**stats,cut=review['cut'],blocks=len(set(tr)),
                odd_failures=c.review(z,runs(frame,1),tr,blocked)['failed'])

def inputs():
    rows=w.inputs()
    assert list(w.NAMES)==['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    assert all(r[1:3]==[66,5] for r in rows) and rows[0][1:25]==rows[1][1:25] and rows[6][1:21]==rows[8][1:21]
    return rows
