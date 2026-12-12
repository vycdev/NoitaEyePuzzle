"""Exact conditional calibration of maximum compatible subset sizes."""
from subset import *
from single import rename
from rotate import index,fast,slow

def optimum(seq,names):
    # Eliminating a selected vertex substitutes every two-edge path
    # through it. A new loop would close a cycle through selected nodes.
    edges=build(seq)
    rev=build([s[::-1] for s in seq])
    allowed=[~(a&b) for a,b in zip(edges,rev)]
    calls=best=0
    def visit(a,b,n,mask):
        nonlocal best,calls
        calls+=1
        if calls>CAP: raise OverflowError
        if n>best: best=n
        if not mask or pop(mask)+n<=best: return
        order=[]
        todo=mask
        colors=0
        while todo:
            colors+=1
            same=todo
            while same:
                bit=same&-same
                v=bit.bit_length()-1
                order.append((v,colors))
                todo^=bit
                same=(same^bit)&~allowed[v]
        for v,c in reversed(order):
            if n+c<=best: break
            mask^=1<<v
            rest=mask&~(a[v]&b[v])
            after,before=a[v]&rest,b[v]&rest
            if after and before:
                f,g=a.copy(),b.copy()
                for u in bits(before): f[u]|=after
                for u in bits(after): g[u]|=before
                visit(f,g,n+1,rest)
            else:
                visit(a,b,n+1,rest)
    visit(edges,rev,0,sum(1<<v for v in names))
    return best,calls

def validate():
    for i in range(100):
        g=rng('partial-tiny',i)
        n=g.randint(2,8)
        seq=[g.sample(range(n),g.randint(1,n)) for _ in range(g.randint(1,7))]
        names=set(range(n))
        answer=max(pop(m) for m in range(1<<n) if feasible([[v for v in s if m>>v&1] for s in seq]))
        assert optimum(seq,names)[0]==answer

def controls(x,fixed,names,arm,i):
    g=rng('partial-'+arm,i)
    y=draw(setup(x,fixed),g)
    chosen=set(g.sample(sorted(names),32))
    common=g.sample(sorted(chosen),32)
    for k,w in enumerate(y):
        s=(set(w)-{w[j] for j in fixed[k]})&chosen
        priority=g.sample(sorted(chosen),32) if arm=='independent' else common
        order=[v for v in priority if v in s]
        if arm=='last':
            seq=sorted(s,key=w[::-1].index,reverse=True)
        else:
            seq=sorted(s,key=w.index)
        mapping=dict(zip(seq,order))
        y[k]=[mapping.get(v,v) for v in w]
        assert all(w[j]==y[k][j] for j in fixed[k])
        assert all(a!=b for a,b in zip(y[k],y[k][1:]))
        visits=[v for v in dict.fromkeys(y[k][::-1] if arm=='last' else y[k]) if v in s]
        assert visits==(order[::-1] if arm=='last' else order)
    return y

def scores(x,fixed,sets,names,idx,check=0):
    values=[]
    calls=[]
    for rev in (False,True):
        seq=[list(dict.fromkeys(v for v in (w[::-1] if rev else w) if v in s and v in names)) for w,s in zip(x,sets)]
        size,num=optimum(seq,names)
        if check: assert size==clique(seq,names)[0]
        if check==2: assert size==branch(seq,names)[0]
        values.append(size)
        calls.append(num)
    rows=fast(x,sets,idx)
    if check: assert rows==slow(x,fixed)
    n,f,d=totals((None,rows[0]))
    return (values[0],values[0]-values[1],n,f,d),calls

def trial(x,fixed,sets,names,idx,key,m):
    plan=setup(x,fixed)
    obs,counts=scores(x,fixed,sets,names,idx,2 if key=='eye' else 1)
    first,delta,n,f,d=obs
    laws={}
    for law in ('N','label'):
        hits=[0]*4
        hist=Counter()
        for j in range(m):
            g=rng(f'partial-{key}-{law}',j)
            w=draw(plan,g) if law=='N' else rename(x,sets,g)
            (u,v,z,a,b),nodes=scores(w,fixed,sets,names,idx,j<2)
            hist[u,v]+=1
            counts.extend(nodes)
            hits[0]+=u>=first
            hits[1]+=v>=delta
            hits[2]+=not z or a*n>=f*z
            hits[3]+=not z or b*n>=d*z
        laws[law]=dict(hits=hits,hist=[[*p,q] for p,q in sorted(hist.items())] if key=='eye' else None)
    p=[(max(r['hits'][i] for r in laws.values())+1)/(m+1) for i in range(4)]
    def passed(vals,k):
        lo,hi=sorted(vals)
        return k*lo<=.05 and (k-1)*hi<=.05
    return dict(obs=obs,laws=laws,max_nodes=max(counts),nodes=sum(counts),
                call=delta>0 and passed(p[:2],10),rotate=n>0 and min(f,d)>0 and passed(p[2:],8))

def run(part):
    t=time.monotonic()
    x,fixed=load()
    sets=list(map(set,eligible(x,fixed)))
    names={v for v in range(83) if sum(v in s for s in sets)>=2}
    assert len(names)==53
    idx=index(sets)
    out={}
    if part==0:
        validate()
        out['eye']=trial(x,fixed,sets,names,idx,'eye',999)
        print(out['eye']['obs'],[r['hits'] for r in out['eye']['laws'].values()],time.monotonic()-t,flush=True)
    for arm in ['common','independent','last']:
        cases={}
        for i in range(part,24,2):
            y=controls(x,fixed,names,arm,i)
            cases[i]=trial(y,fixed,sets,names,idx,f'{arm}-{i}',199)
            a,b=cases[i]['obs'][:2]
            if arm=='common': assert a>=32
            if arm=='last': assert a-b>=32
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases.values()),sum(c['rotate'] for c in cases.values()),time.monotonic()-t,flush=True)
    out['seconds']=time.monotonic()-t
    (OUT/f'partial{part}.json').write_text(json.dumps(out,separators=(',',':'))+'\n')

if __name__=='__main__': run(int(sys.argv[1]))
