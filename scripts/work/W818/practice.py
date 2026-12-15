"""Small exhaustive cases, physical alternating NC100 controls and fork lengths."""
import statistics
from operator import itemgetter
from base import *

def physical(texts,B,key):
    R=key['slots'],key['odd']
    out=[]
    for text in texts:
        deck=B
        row=[]
        for t,x in enumerate(text):
            row.append(deck[R[t%2][x]])
            deck=key['U'][x](deck)
        out.append(row)
    return out

def inverse_positions(texts,B,key,z):
    back=[[u.index(x) for x in range(len(B))] for u in key['Ulist']]
    for text,row in zip(texts,z):
        position=[B.index(x) for x in range(len(B))]
        for t,(x,y) in enumerate(zip(text,row)):
            assert position[y]==key['odd' if t&1 else 'slots'][x]
            position=[back[x][s] for s in position]

def draw(texts,lang,B,frame,r,counts,odd_break=False):
    for _ in range(1000):
        k=w.nc.make_key('NC100',len(w.book(lang)[1]),r)
        k['odd']=r.sample(k['slots'],len(k['slots']))
        if k['odd']==k['slots']:
            counts['identical']+=1
            continue
        z=physical(texts,B,k)
        if any(a[0]==c.bar(B,frame) for a in z):
            counts['first']+=1
            continue
        if any(w.nc.has_double(row) for row in z):
            counts['double']+=1
            continue
        if odd_break and not any(w.conflicts(z,0,runs(frame,1))):
            counts['no_odd_break']+=1
            continue
        return z,k
    raise RuntimeError('redraw limit')

def packets(arm='practice'):
    rows=inputs()
    for lang,cell,k in it.product(('EN','FI'),CELLS,range(2)):
        stop,frame,inv=cell
        r=rng(arm,lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        texts,draws=w.packet(lang,frame,list(map(len,rows)),r)
        counts=Counter()
        z,key=draw(texts,lang,B,frame,r,counts,True)
        inverse_positions(texts,B,key,z)
        h=max(map(len,z))
        while True:
            tr,over=c.uneven(h,r)
            if over and len(set(list(Counter(tr).values())[:-1]))>=2:break
        qs=c.masks(stop,inv,h)
        g=w.print_cards(B,frame,z,83,[qs[j] for j in tr])
        wire=[a[:frame]+b for a,b in zip(rows,g)]
        yield wire,z,tr,dict(lang=lang,cell=cell,rep=k,redrawn=counts,text_tries=draws,clip=over,
                printed_doubles=len(c.failures(g,83)),fixed_readers=sum(x==y for x,y in zip(key['slots'],key['odd'])))

def practice():
    out=[]
    for rows,z,tr,rec in packets():
        stop,frame,inv=cell=rec['cell']
        actual=replay(rows,w.DECKS,cell,tr,2,z)
        assert actual and actual['odd_failures']
        E=geometry(frame)[0]
        assert check_slots(z,E,1) is None
        wrong=undo(rows,(stop,frame,1-inv),tr)
        blocked=bar(rows,w.DECKS[stop],frame)
        status=c.review(wrong,runs(frame,2),tr,blocked)
        assert not status['failed'] or check_slots(wrong,E,2) is None
        for route in ROUTES:
            for typ,period,valid in [(inv,1,False),(1-inv,2,not(status['failed'] or status['bars']))]:
                m,ans=c.solve(route,c.body(rows,frame),runs(frame,period),stop,typ,blocked,fixed=tr)
                assert m['status']==int(valid)
                if valid:assert replay(rows,w.DECKS,(stop,frame,typ),ans,period)
        out.append(dict(**rec,truth=actual,wrong_failures=status['failed'],wrong_bars=status['bars']))
    assert len(out)==48
    return out

def forks():
    out=[]
    for lang,k in it.product(('EN','FI'),range(1,5)):
        r=rng('forks',lang,k)
        src,_=w.book(lang)
        xs=[]
        counts=Counter()
        for i in range(2000):
            stop,frame,inv=CELLS[i%12]
            B=w.DECKS[stop]
            texts=w.nc.make_pair(r,src,k)
            z,key=draw(texts,lang,B,frame,r,counts)
            q=c.masks(stop,inv,80)
            tr,_=c.uneven(80,r)
            g=w.print_cards(B,frame,z,83,[q[j] for j in tr])
            assert [x==y for x,y in zip(*z)]==[x==y for x,y in zip(*g)]
            v=w.nc.xq([a!=b for a,b in zip(*z)][20:],4)
            assert w.v.fork_length(*g,20,4)==((40,True) if v is None else (v,False))
            xs.append(v or 41)
        out.append(dict(lang=lang,k=k,redrawn=counts,n=len(xs),median=statistics.median(xs),
                        le4=sum(v<=4 for v in xs),censored=xs.count(41),same=len(xs)))
    return out

def tiny():
    counts=Counter()
    r=rng('tiny')
    for h in range(1,12):
        for limit in (3,6,16):
            menu=[]
            for cuts in range(1<<(h-1)):
                marks=[0]+[j for j in range(1,h) if cuts>>(j-1)&1]+[h]
                if all((2 if b<h else 1)<=b-a<=limit for a,b in zip(marks,marks[1:])):
                    menu.append([a for a,b in zip(marks,marks[1:]) for _ in range(b-a)])
            assert len(menu)==c.paths(h,limit)
            for n,inv,live in it.product((3,5),(0,1),(True,False)):
                stop=r.randrange(100)
                q=c.generic(stop,inv,h,n,n-1)
                blocked=r.randrange(n)
                # Same prefixes, multiple offsets and common moves. Uses no
                # double restriction in the slot checker (tested separately).
                word=[[r.randrange(n) for _ in range(h)] for p in range(3)]
                word[1][:h//2]=word[0][:h//2]
                if h>=4:word[2][1:h-1]=word[0][:h-2]
                V=flatten(word)
                E=[(i,k) for i,k in it.combinations(V,2) if V[i]==V[k]]
                U=list(it.permutations(range(n)))
                R=r.choice(U),r.choice(U)
                key=dict(slots=R[0],odd=R[1],U=[itemgetter(*r.choice(U)) for x in range(n)])
                z=physical(word,list(range(n)),key)
                assert check_slots(z,E,2,n) is not None
                tr=r.choice(menu)
                g=([[q[s][x] for x,s in zip(row,tr)] for row in z] if live else
                   [[r.randrange(n) for _ in range(h)] for p in range(3)])
                if h>2:
                    g[2].pop()
                    E=[(i,k) for i,k in E if k!=2*N+h-1]
                allruns=[(i//N,i%N,k//N,k%N,m) for i,k,m in j.implied(E) if m>=2]
                for period in (1,2):
                    spans=[s for s in allruns if (s[1]-s[3])%period==0]
                    if len(spans)>32:counts['split_tiny_menus']+=1
                    full=[]
                    want=[]
                    for path in menu:
                        zz=[[q[s].index(x) for x,s in zip(row,path)] for row in g]
                        counts['paths']+=1
                        ok=all(([a.index(x) for x in a]==[b.index(x) for x in b])
                               for p,i,d,k,m in spans for a,b in [(zz[p][i:i+m],zz[d][k:k+m])])
                        slots=check_slots(zz,E,period,n)
                        assert slots is None or ok
                        counts['run_ok_slot_fail']+=ok and slots is None
                        if ok and not c.failures(zz,blocked):
                            want.append(path)
                            if slots is not None:full.append(path)
                        if len(spans)>32:
                            for route in ROUTES:
                                valid=all(c.solve(route,g,spans[t:t+32],stop,inv,blocked,limit,2,n,fixed=path)[0]['status']==1
                                          for t in range(0,len(spans),32))
                                assert valid==(path in want)
                    counts['slot_and_bar_passes']+=len(full)
                    for route in (ROUTES if len(spans)<=32 else ()):
                        m,ans=c.solve(route,g,spans,stop,inv,blocked,limit,2,n,count=True)
                        assert m['ways']==len(want) and (ans in want if want else ans is None)
                    counts['cases']+=1
                    counts['passes']+=len(want)
                    counts['no' if not want else 'all' if len(want)==len(menu) else 'mixed']+=1
    assert min(counts[k] for k in ('no','mixed','all','run_ok_slot_fail'))>0
    return counts

if __name__=='__main__':
    tic=time.process_time()
    start=time.monotonic()
    if sys.argv[1:] == ['forks']:
        f=forks()
        print(f)
        save('forks',dict(forks=f,cpu=time.process_time()-tic,elapsed=time.monotonic()-start))
    else:
        t=tiny()
        print('tiny',t,flush=True)
        p=practice()
        print('practice',len(p),flush=True)
        save('practice',dict(tiny=t,practice=p,cpu=time.process_time()-tic,elapsed=time.monotonic()-start))
