"""Common multiplicities, two placements. Explore only supplied pairs."""
from collections import Counter
import itertools
import random
from common import *
from assign import Limit
from capacity import prepare
from complete import alloc
from separate import increasing
from widen import direct


def fixed_try(p,s,prep,hist,lim):
    fixed,req,free=prep[:3]
    book=[None]*p.n
    for x,f in enumerate(fixed):
        for j in f:book[j]=x
    diff=[m-len(f) for m,f in zip(hist,fixed)]
    real=[x for x in range(p.A) if fixed[x] and diff[x]]
    fillers=[x for x in range(p.A) if not fixed[x] for _ in range(hist[x])]
    L=len(free)
    if real:
        eq=[];counts=[diff[x] for x in real]
        if fillers:counts.append(len(fillers))
        assert sum(counts)==L
        for k,x in enumerate(real):
            m=hist[x]
            for a,b,q in req[x]:
                u=sum(i<a for i in free);v=sum(i<b for i in free)
                d=sum(i<b for i in fixed[x])-sum(i<a for i in fixed[x])
                eq.extend([k,u,v,q[m]-m*(a>b)-d])
        out=(I*L)();vis=I()
        z=alloc.allocate(L,len(counts),(I*len(counts))(*counts),len(eq)//4,(I*len(eq))(*eq),
                         lim.maxnodes-lim.nodes,lim.deadline-time.process_time(),out,C.byref(vis))
        lim.nodes+=vis.value
        if z<0:raise TimeoutError
        if z==0:return
        for i,k in zip(free,out):
            book[i]=real[k] if k<len(real) else fillers.pop()
    else:
        for i in free:book[i]=fillers.pop()
    check(p,s,book)
    assert [book.count(x) for x in range(p.A)]==hist
    return book


def setup(ps,ss):
    codes=[domains(p,s) for p,s in zip(ps,ss)]
    if not all(c==3 for c,ms in codes):return
    ms=[sorted(set(a)&set(b)) for a,b in zip(codes[0][1],codes[1][1])]
    if not all(ms):return
    possible={0}
    for opt in ms:possible={i+m for i in possible for m in opt if i+m<=ps[0].n}
    if ps[0].n not in possible:return
    prep=[prepare(p,s) for p,s in zip(ps,ss)]
    f,g=[q[0] for q in prep]
    spare=[x for x in range(ps[0].A) if not f[x] and not g[x]]
    slack=ps[0].n-sum(map(min,ms))
    active=[x for x,opts in enumerate(ms) if not spare or
            (x not in spare and not (opts[0]==len(f[x])==len(g[x])))]
    ms=[[v for v in m if v<=m[0]+slack] for m in ms]
    return prep,ms,spare,slack,active


def vectors(config,n):
    prep,ms,spare,slack,active=config
    for sizes in increasing([ms[x] for x in active],slack):
        hist=[v[0] for v in ms]
        for x,m in zip(active,sizes):hist[x]=m
        if spare:hist[spare[0]]+=n-sum(hist)
        if sum(hist)!=n:continue
        yield hist


def trial(ps,ss,config,lim,maxvectors):
    if not config:return False,0
    tries=0
    for hist in vectors(config,ps[0].n):
        if tries>=maxvectors:return None,tries
        tries+=1
        books=[]
        for p,s,prep in zip(ps,ss,config[0]):
            b=fixed_try(p,s,prep,hist,lim)
            if b is None:break
            books.append(b)
        if len(books)==2:
            assert Counter(books[0])==Counter(books[1])
            return books,tries
    return False,tries


def controls():
    from controls import toy
    rng=random.Random(742)
    tally=Counter()
    for n,A in [(4,2),(5,3),(6,3)]:
        allbooks=[z for z in itertools.product(range(A),repeat=n) if len(set(z))==A]
        for rep in range(160):
            L=4
            ss=[bytes(rng.randrange(A) for _ in range(L)) for _ in range(2)]
            k=bytes(rng.randrange(n) for _ in range(L))
            q=bytes(v%m if m else 0 for v in k for m in range(n+1))
            ps=[];feasible=[]
            for s in ss:
                p=toy(n,A,k,q,s,rng.choice(allbooks))
                ps.append(p)
                feasible.append({tuple(b.count(x) for x in range(A)) for b in allbooks
                                 if toy(n,A,k,q,s,b)==p})
            got,_=trial(ps,ss,setup(ps,ss),Limit(),10000)
            sat=bool(feasible[0]&feasible[1])
            assert bool(got)==sat
            tally['tiny']+=1;tally['sat']+=sat
    for st in settings():
        if st.word!=WORDS[0]:continue
        src,starts,_=source(st.lang)
        ss=[];gs=[]
        for t in (24,20):
            i=rng.choice(starts)
            s=src[i:i+t];ss.append(s)
            st.book=''.join(rng.sample(st.book,len(st.book)))
            gs.append(W.encode(st,''.join(st.alpha[x] for x in s)))
        ps=[packet(st,g) for g in gs]
        b,_=trial(ps,ss,setup(ps,ss),Limit(),10000)
        assert b
        for book,s,g in zip(b,ss,gs):forward(st,book,s,g)
        tally['plants']+=1
    return tally


def candidates():
    before=time.process_time()
    wires,_=inputs()
    split={r['cell']:r for r in json.loads((OUT/'separate.json').read_text())['cells']}
    rem={(r['cell'],r['panel'],r['offset']):r['code'] for r in json.loads((OUT/'remainder.json').read_text())['cells']}
    counts={r['cell']:r['stats'].get('sum_pass',0) for r in json.loads((OUT/'reconcile.json').read_text())['cells']}
    for st in settings():
        name=label(st)
        if not counts.get(name):continue
        failed={(j,i) for j,i,cert in split[name]['failures'] if cert or rem[name,j,i]==3}
        src,starts,_=source(st.lang)
        gs=[w[st.start:st.start+a] for a,w in zip((24,20),wires)]
        ps=[packet(st,g,True) for g in gs]
        local=[]
        lim=Limit(before+1500)
        for p in ps:
            code=screen(p,src,starts)[0]
            local.append([(0,i) for i,v in zip(starts,code) if v==3])
        actual=0
        for pair in direct(ps,[src],local):
            lim.visit(True)
            ij=[i for md,i in pair]
            if any(k in failed for k in enumerate(ij)):continue
            ss=[src[i:i+len(p.k)] for i,p in zip(ij,ps)]
            config=setup(ps,ss)
            if config:
                actual+=1
                yield st,gs,ps,ij,ss,config,lim
        assert actual==counts[name]


def main():
    before=time.process_time()
    ctrl=controls()
    print(ctrl,flush=True)
    rows=[]
    for st,gs,ps,ij,ss,config,lim in candidates():
        n0=lim.nodes
        b,tries=trial(ps,ss,config,lim,24)
        if b:
            for book,s,g in zip(b,ss,gs):forward(st,book,s,g)
        rows.append(dict(cell=label(st),ij=ij,tries=tries,nodes=lim.nodes-n0,
             status='replayed' if b else 'needs_proof' if b is False else 'pending'))
        if len(rows)%50==0:print(len(rows),round(time.process_time()-before,2),flush=True)
    assert len(rows)==545
    print(Counter(r['status'] for r in rows))
    save('shared.json',dict(controls=ctrl,cpu=time.process_time()-before,cells=rows))


if __name__=='__main__':main()
