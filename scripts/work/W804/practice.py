"""Independent enumeration on small graphs and physical nine-panel controls."""
from itertools import product
from time import process_time, monotonic
from statistics import median
import model as M
from model import B,L,I,IDS,D,rng,Counter
from decision import process,decide


def tiny(proc):
    counts = Counter()
    shapes = [(0,2),(0,3),(1,2),(1,3)]
    def test(m,edges,tag):
        rev={key:set(D.members(v)) for key,v in reversed(list(edges.items()))}
        n=max(v for u,v in edges)+1
        exists = any(all((x[a]-x[b])%m in allowed for (a,b),allowed in rev.items())
                     for x in product(range(m),repeat=n))
        stats,sol = decide(proc,m,edges,rev)
        assert stats['F']!='UNKNOWN' and (sol is not None)==exists
        alt,answer = D.decide(m,edges,rev)
        assert alt['status']!='UNKNOWN' and (answer is not None)==exists
        counts[tag+'_'+stats['F']]+=1
        if not exists and all(edges.values()):
            counts['nonlocal']+=1
        if stats.get('checked',0)>1:
            counts['branch_proofs']+=1
    for m in (2,3):
        for masks in product(range(1<<m),repeat=4):
            test(m,dict(zip(shapes,masks)),'all'+str(m))
    r=rng('disjoint')
    for i in range(160):
        m=3 if i%2 else 4
        edges={(u,v+1):r.randrange(1,1<<m) for u,v in shapes}
        edges[2,5]=r.randrange(1,1<<m)
        test(m,edges,'disjoint')
    for m in (2,3,4,5,6,7,8):
        test(m,dict(zip(shapes,[1,1,1,2])),'inconsistent')
    # Nontrivial split cover: any two rows must have different values
    # modulo two, at the three pairwise clocks of a triangle.
    alt={(0,3):5,(1,3):10,(1,4):5,(2,4):10,(0,5):5,(2,5):10}
    test(4,alt,'parity')
    # Adjacent edges all leave at least two choices at root, but no
    # colouring of K4 in three values. A fresh clock for each pair.
    graph={}
    v=4
    for i in range(4):
        for j in range(i):
            graph[i,v]=1
            graph[j,v]=6
            v+=1
    info,sol=decide(proc,3,graph,{e:set(D.members(v)) for e,v in graph.items()})
    assert sol is None and info['checked']>1 and info['F']=='proof'
    assert decide(proc,3,graph,{e:set(D.members(v)) for e,v in graph.items()},(0,1))[0]['F']=='UNKNOWN'
    assert decide(proc,3,graph,{e:set(D.members(v)) for e,v in graph.items()},(1,0))[0]['F']=='UNKNOWN'
    return dict(counts=counts,colour=info,zero_caps=2)


def plant(cid,mode,seed='control'):
    c=I.cell(cid)
    r=rng(seed,cid,mode)
    word=r.choice(L.KEYS)
    alpha,H=M.key(c,word)
    k=c.tape
    reset=30
    if mode!='literal':
        H=[r.randrange(30) for _ in range(83)]
        reset=r.randrange(31)
    if mode=='free':
        k=[r.randrange(30) for _ in c.tape]
        # Reject accidental borders, including a one-symbol overlap.
        while any(k[:136-l]==k[l:136] for l in range(1,136)):
            k=[r.randrange(30) for _ in c.tape]
    assert len(set(H))<len(H)
    book=B.book('FI30')
    js=[]
    for n in M.lengths:
        offset=r.randrange(len(book)-n)
        js.append([alpha.index(ch) for ch in book[offset:offset+n+1-c.frame]])
    for p0,t in ((0,25),(6,21)):
        for p in (p0+1,p0+2):
            js[p][:t-c.frame]=js[p0][:t-c.frame]
        for p,j in enumerate(r.sample(range(30),3)):
            js[p0+p][t-c.frame]=j
    if c.frame==1:
        for j in js[1:]:
            j[:2]=js[0][:2]
    w=[M.emit(c,[B.C0[p],66,5][:c.frame],seq,reset,H,k) for p,seq in enumerate(js)]
    return c,w,js,reset,H,k


def practice(proc,seeds=('control',),limit=1):
    rows=[]
    for seed in seeds:
        for cid in IDS:
            for mode in ('literal','supplied','free'):
                c,wires,js,r,H,k=plant(cid,mode,seed)
                ys,ev=I.traces(c,wires)
                M.replay(c,wires,ys,r,H,k,js)
                stats,R,edges,rev=M.check(c,wires,ys)
                assert r in R and (mode=='free' or stats['S']=='yes')
                true_sol=dict(enumerate(H))
                true_sol.update({t+83:-d%30 for t,d in enumerate(k)})
                D.verify(30,rev,true_sol,None)
                if mode=='literal':
                    assert any(len(x[2])==9 for x in M.literal(c,wires,ys))
                res,sol=decide(proc,30,edges,rev,(limit,limit*2))
                if sol is not None:
                    M.replay_free(c,wires,ys,min(R),sol)
                else:
                    assert res['F']=='UNKNOWN'
                row=dict(cid=cid,mode=mode,seed=seed,**stats,**res)
                rows.append(row)
                print(cid,mode,stats['multi'],res,flush=True)
    return rows


def forks():
    out={}
    for lang in ('EN27','FI30'):
        source=B.book(lang)
        cells=[L.Cell(i-(4 if lang=='EN27' else 0)) for i in IDS]
        menu=[(c,word,*M.key(c,word)) for word in L.KEYS for c in cells]
        for length in range(1,5):
            r=rng('fork',lang,length)
            hist=Counter()
            for i in range(2000):
                c,word,alpha,H=menu[i%len(menu)]
                s=r.randrange(len(source)-64+1)
                js=[alpha.index(x) for x in source[s:s+64]]
                changed=js.copy()
                for pos in range(20,20+length):
                    changed[pos]=(js[pos]+r.randrange(1,c.A))%c.A
                head=[B.C0[0],66,5][:c.frame]
                a,b=[M.emit(c,head,x,c.A,H,c.tape)[20+c.frame:] for x in (js,changed)]
                assert a[0]!=b[0]
                x=next((j for j in range(1,41) if a[j:j+4]==b[j:j+4]),40)
                hist[x]+=1
                # Check the coalescence law after the last edit.
                y=next((j for j in range(length-1,40) if a[j]==b[j]),40)
                if y<40:
                    assert a[y:]==b[y:]
                assert x==y
            out[lang+str(length)]=dict(hist=hist,median=median(hist.elements()),
                                       fast=sum(hist[j] for j in range(1,5)),censor=hist[40])
    return out


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    with process() as proc:
        small=tiny(proc)
        print(small,flush=True)
        cases=practice(proc)
    x=forks()
    print({k:(v['median'],v['fast'],v['censor']) for k,v in x.items()})
    M.save('practice',dict(small=small,cases=cases,forks=x,python=process_time()-t,wall=monotonic()-w))
