"""Small full enumeration, controlled packets, return distances after edits."""
import statistics
from model import *

def tiny():
    hist=Counter()
    r=rng('tiny')
    for h,n,inv,live in it.product(range(6,14),(4,7),(0,1),(True,False)):
        stop=r.randrange(100)
        frame=1
        cell=(stop,frame,inv)
        Q=c.generic(stop,inv,h,n,n-1)
        blocked=r.randrange(n)
        L=r.randint(1,h-4)
        width=h-2-L
        spans=[(0,L,1,L+2,width)]
        E=[(L+i,d.N+L+2+i) for i in range(width)]
        for q,cap in [(2,16),(3,6),(4,5)]:
            rule=(r.choice([1,n-1]),r.choice('RF'),q)
            b=bins(stop,h,rule,n)
            assert b==bins2(stop,h,rule,n)
            if live:
                tr,_=calendar([r.randint(2,cap) for _ in range(q)],b)
                z=[[(blocked+1+t)%n for t in range(m)] for m in (h-1,h)]
                g=[[Q[s][x] for x,s in zip(row,tr)] for row in z]
            else:
                g=[[r.randrange(n) for _ in range(m)] for m in (h-1,h)]
            data=pack(g,spans,cell,blocked,n)
            known={}
            # Enumerate cut sets, then separately enumerate all nominal tables.
            for bits in range(1<<(h-1)):
                starts=[0]+[j for j in range(1,h) if bits>>(j-1)&1]+[h]
                if not all((1 if e==h else 2)<=e-s<=cap for s,e in zip(starts,starts[1:])):continue
                path=tuple(s for s,e in zip(starts,starts[1:]) for i in range(s,e))
                zz=[[Q[s].index(x) for x,s in zip(row,path)] for row in g]
                ok=holes.ok(zz,spans,set())
                assert ok==(d.check_slots(zz,E,2,n) is not None)
                known[path]=ok and not c.failures(zz,blocked)
                hist['paths']+=1
            want=set()
            good=0
            for tab in it.product(range(2,cap+1),repeat=q):
                # A countdown, independent of the block iterator.
                path=[]
                remain=0
                for t in range(h):
                    if not remain:
                        s=t
                        remain=tab[b[t]]
                    path.append(s)
                    remain-=1
                hist['tables']+=1
                if known[tuple(path)]:
                    good+=1
                    want.add(partial(tab,b,path))
                    hist['clipped']+=bool(remain)
                    hist['unused']+=len({b[s] for s in path})<q
            for route in [0,2]:
                res,codes=solve(data,b,q,route,cap=cap)
                assert codes==sorted(want) and res['tables']==good
            if cap==16:
                proj=tm.raw(g,spans,stop,inv,blocked,n=n,name='calendar')
                assert proj['ways']==sum(known.values())
                if proj['ways']:
                    for route in (0,1):
                        res,codes=solve(data,b,q,route,proj)
                        assert codes==sorted(want) and res['tables']==good
                    hist['projected']+=1
            hist['good']+=good
            hist['cases']+=1
            hist['none' if not good else 'all' if good==(cap-1)**q else 'mixed']+=1
    assert min(hist[k] for k in ('clipped','unused','all','mixed','none','projected'))>0
    return hist

def truth(r,b,q):
    for tries in range(1,50001):
        tab=[r.randint(2,16) for i in range(q)]
        tr,clip=calendar(tab,b)
        used={b[s] for s in tr}
        if clip and 2<=len(used)<q and len({tab[x] for x in used})>=2:
            return tab,tr,clip,tries
    raise RuntimeError('unable to generate a clipped case with unused bins')

def packets(rows):
    out=[]
    for i,(lang,cell,k) in enumerate(it.product(('EN','FI'),d.CELLS,range(2))):
        stop,frame,inv=cell
        rule=RULES[(5*i+i//12)%12]
        q=rule[-1]
        r=rng('practice',lang,*cell,k)
        texts,draws=w.packet(lang,frame,list(map(len,rows)),r)
        B=w.DECKS[stop]
        counts=Counter()
        z,key=pr.draw(texts,lang,B,frame,r,counts,True)
        pr.inverse_positions(texts,B,key,z)
        h=max(map(len,z))
        b=bins(stop,h,rule)
        tab,tr,clip,tries=truth(r,b,q)
        masks=c.masks(stop,inv,h)
        def print_rows(path):
            g=w.print_cards(B,frame,z,83,[masks[x] for x in path])
            return [a[:frame]+v for a,v in zip(rows,g)]
        wire=print_rows(tr)
        v=verify(wire,w.DECKS,cell,tr,z,False)
        assert v['odd_failures']
        assert d.check_slots(z,d.edges(frame),1) is None
        bad=d.undo(wire,(stop,frame,1-inv),tr)
        wrong=c.review(bad,d.runs(frame,2),tr,d.bar(wire,B,frame))
        assert not wrong['failed'] or d.check_slots(bad,d.edges(frame),2) is None
        data=pack(c.body(wire,frame),d.runs(frame,2),cell,d.bar(wire,B,frame))
        a,codes=solve(data,b,q,0)
        m,recheck=solve(data,bins2(stop,h,rule),q,2)
        assert a['tables']==m['tables'] and codes==recheck and partial(tab,b,tr) in codes
        # Change only a later use of one bin and reprint. The perturbed
        # calendar still satisfies every copy and bar. No table can realize it.
        starts=sorted(set(tr))
        s=next(s for s in starts[:-1] if b[s] in {b[u] for u in starts if u<s} and h-s>16)
        wronglen=2 if tab[b[s]]!=2 else 3
        altered=tr[:s]+[s]*wronglen
        while len(altered)<h:
            u=len(altered)
            altered.extend([u]*tab[b[u]])
        altered=altered[:h]
        assert verify(print_rows(altered),w.DECKS,cell,altered,z,False)
        seen={}
        for u,length in Counter(altered).items():
            if b[u] in seen and length!=seen[b[u]]:
                assert u==s and u+length<h
                break
            seen[b[u]]=length
        else:raise AssertionError
        out.append(dict(lang=lang,cell=cell,rule=name(rule),rep=k,redrawn=counts,text_tries=draws,
                    table_tries=tries,clip=clip,unused=decode(partial(tab,b,tr),q).count(0),
                    wrong_conflicts=wrong['failed'],wrong_bars=wrong['bars'],contradiction=s,
                    printed_doubles=len(c.failures(c.body(wire,frame),83)),truth=v,ways=a['tables'],
                    classes=len(codes),forward=a['nodes'],middle=m['nodes']))
    assert len(out)==48 and len({x['rule'] for x in out})==12
    return out

def forks():
    out=[]
    for lang,k in it.product(('EN','FI'),range(1,5)):
        r=rng('edits',lang,k)
        src,_=w.book(lang)
        xs=[]
        counts=Counter()
        for i in range(2000):
            cell,rule=STREAMS[i%len(STREAMS)]
            stop,frame,inv=cell
            B=w.DECKS[stop]
            texts=w.nc.make_pair(r,src,k)
            z,key=pr.draw(texts,lang,B,frame,r,counts)
            masks=c.masks(stop,inv,80)
            tr,_=calendar([r.randint(2,16) for _ in range(rule[-1])],bins(stop,80,rule))
            g=w.print_cards(B,frame,z,83,[masks[j] for j in tr])
            assert [a==b for a,b in zip(*z)]==[a==b for a,b in zip(*g)]
            v=w.nc.xq([a!=b for a,b in zip(*z)][20:],4)
            assert w.v.fork_length(*g,20,4)==((40,True) if v is None else (v,False))
            xs.append(v or 41)
        out.append(dict(lang=lang,k=k,redrawn=counts,n=len(xs),median=statistics.median(xs),
                        le4=sum(v<=4 for v in xs),censored=xs.count(41)))
    return out

if __name__=='__main__':
    tic=time.process_time()
    start=time.monotonic()
    rows=preflight()
    t=tiny()
    print('tiny',t,flush=True)
    p=packets(rows)
    print('practice',len(p),flush=True)
    f=forks()
    print(f,flush=True)
    save('validation',dict(tiny=t,practice=p,forks=f,cpu=time.process_time()-tic,wall=time.monotonic()-start))
