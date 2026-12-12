"""Exhaustive sensitivity to location, orientation, gap and spelling."""
from linked import *
from collections import defaultdict

def variants(a,t):
    left=tags(a,'',False)
    right=tags('',t,False)
    shared=sorted(set(a)&set(t))
    def make(bits):
        shifts=dict(zip(shared,bits))
        return left+[(c,h^shifts.get(c,0)) for c,h in right]
    keys={}
    for bits in product(range(2),repeat=len(shared)):
        w=make(bits)
        k=partition(w)
        count=sum(v in left for v in w[len(a):])
        keys[k]=count
    return keys

def free(w,g):
    # Every sign class refines a single letter class.
    seen={}
    bank=defaultdict(set)
    for c,v in zip(w,g):
        if seen.setdefault(v,c)!=c: return False
        bank[c].add(v)
        if len(bank[c])>2: return False
    return True

def local(w,g):
    return all((g[i]==g[j])==(w[i:j].count(c)%2==0)
        for i,c in enumerate(w) for j in range(i+1,len(w)) if w[j]==c)

def check(a,t,u,v):
    # Independent unrestricted two-sign check from the two sets of positions.
    g=u+v
    w=a+t
    if len(set(zip(w,g)))!=len(set(g)): return False,False
    if any(len({s for s,c in zip(g,w) if c==k})>2 for k in set(w)): return False,False
    if not (local(a,u) and local(t,v)): return True,False
    # In a bank of size two, local alternation leaves only a relative swap.
    return True,True

def starts(b,n,reverse):
    for i in range(1,len(b)-n+1):
        z=b[i:i+n]
        yield i,z[::-1] if reverse else z

def run(bodies,a,t,ra,rt):
    keys=variants(a,t)
    carried,reset=[partition(tags(a,t,r)) for r in (False,True)]
    counts={k:Counter() for k in ('AT','TA')}
    examples=[]
    for p,b in enumerate(bodies):
        for (x,u),(y,v) in product(starts(b,len(a),ra),starts(b,len(t),rt)):
            if x+len(a)<=y: order='AT'
            elif y+len(t)<=x: order='TA'
            else: continue
            c=counts[order]
            c['pairs']+=1
            g=u+v
            k=partition(g)
            ok=free(a+t,g)
            assert check(a,t,u,v)==(ok,k in keys)
            if ok:
                reuse=sum(s in u for s in v)
                c['free']+=1
                c['free4']+=reuse>=4
                if k in keys:
                    assert keys[k]==reuse
                    c['phase']+=1
                    c['phase4']+=reuse>=4
                    c['carry']+=k==carried
                    c['reset']+=k==reset
                examples.append([p,x,y,reuse,k in keys])
    return dict(counts=counts,examples=examples,signatures=len(keys))

def controls(a,t):
    keys=variants(a,t)
    n=len(a)
    for k in keys:
        g=list(k)
        assert free(a+t,g) and check(a,t,g[:n],g[n:])==(True,True)
        g[n]=g[0]
        assert a[0]!=t[0]
        assert not free(a+t,g) and check(a,t,g[:n],g[n:])==(False,False)
        g=list(k)
        g[n+t.rindex('O')]=g[n+t.index('O')]
        assert free(a+t,g) and check(a,t,g[:n],g[n:])==(True,False)
        assert partition(g) not in keys
    return len(keys)

if __name__=='__main__':
    tic=time.monotonic()
    b,_,_=load()
    result={}
    for a in (A,B):
        print('controls',a,controls(a,T))
        for ra,rt in product(range(2),repeat=2):
            z=run(b,a,T,ra,rt)
            result[f'{a}-{ra}{rt}']=z
            print(a,ra,rt,z['counts'],z['signatures'])
    result['seconds']=time.monotonic()-tic
    print(result['seconds'])
    (OUT/'windows.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
