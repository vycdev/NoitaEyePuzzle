"""Enumerated tiny paths, full truth replays, wrong directions and X4."""
from common import *
import statistics

def tiny(extra=False):
    # Independent exhaustive enumeration by subsets of internal seams.
    r=rng('tiny')
    cases=tot=ok=both=no=allok=0
    for h in range(1,14):
        for lo,limit in ([(1,4),(1,16),(2,25)] if extra else [(2,4),(2,6),(3,5),(2,16)]):
            menu=[]
            for cuts in range(1<<(h-1)):
                marks=[0]+[j for j in range(1,h) if cuts>>(j-1)&1]+[h]
                if all((lo if b<h else 1)<=b-a<=limit for a,b in zip(marks,marks[1:])):
                    menu.append([a for a,b in zip(marks,marks[1:]) for _ in range(b-a)])
            assert len(menu)==paths(h,limit,lo)
            for n,inv,live in it.product([3,5,7],[0,1],[False,True]):
                stop=r.randrange(100)
                stride=n-1+r.randrange(2)
                Q=generic(stop,inv,h,n,stride)
                bar=r.randrange(n)
                # Several overlapping links, different signed offsets.
                rows=[[r.randrange(n) for _ in range(h)] for p in range(3)]
                spans=[(0,0,1,h//3,h-h//3),(2,h//4,1,0,h-h//4),(2,0,0,0,h)]
                if live:
                    tr=r.choice(menu)
                    z=[(bar+1+t)%n for t in range(h)]
                    rows=[[Q[s][(v+p)%n] for s,v in zip(tr,z)] for p in (0,1,0)]
                    # The second row's starting card must also differ from bar.
                elif h>3:
                    rows[-1].pop()
                    spans=spans[:1]+[(2,0,0,1,h-1)]
                def valid(path):
                    z=[[Q[s].index(x) for x,s in zip(row,path)] for row in rows]
                    for p in z:
                        if p[0]==bar or any(a==b for a,b in zip(p,p[1:])):return False
                    for p,a,q,b,m in spans:
                        L=z[p][a:a+m]; R=z[q][b:b+m]
                        if not len(set(L))==len(set(R))==len(set(zip(L,R))):return False
                    return True
                want=[j for j in menu if valid(j)]
                if live:assert tr in want
                for route in (ROUTES+("events",) if extra else ROUTES):
                    got,ans=solve(route,rows,spans,stop,inv,bar,limit,lo,n,stride,count=True)
                    assert got['ways']==len(want) and (ans in want if want else ans is None)
                cases+=1;tot+=len(menu);ok+=len(want)
                no+=not want;both+=0<len(want)<len(menu);allok+=len(want)==len(menu)
    assert min(no,both,allok)>0
    return dict(cases=cases,paths=tot,compatible=ok,no=no,mixed=both,all=allok)

def practice(rows,check=None):
    out=[]
    sizes=list(map(len,rows))
    for lang,cell,k in it.product(['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('practice',lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        texts,draws=w.packet(lang,frame,sizes,r)
        z,tries,key=w.internal(texts,lang,B,frame,r)
        # Replay reads by moving the cards' positions, reversing each gather.
        for text,zz in zip(texts,z):
            slot=[B.index(i) for i in range(83)]
            for x,y in zip(text,zz):
                assert slot[y]==key['slots'][x]
                U=key['Ulist'][x]
                back=[0]*83
                for i,j in enumerate(U):back[j]=i
                slot=[back[t] for t in slot]
        if check:check(z,frame)
        h=max(sizes)-frame
        # Raw W1 c36..52 belongs to both 3 and 5, W4 c79..98 to 7 and 14.
        while True:
            tr,over=uneven(h,r)
            sizes_used=Counter(tr).values()
            if over and len(set(list(sizes_used)[:-1]))>=2 and all(
                    tr[a-frame]!=tr[b-frame] for a,b in [(36,52),(79,98)]):break
        qs=masks(stop,inv,h)
        g=w.print_cards(B,frame,z,83,[qs[i] for i in tr])
        wire=[row[:frame]+y for row,y in zip(rows,g)]
        assert w.openings(wire,frame)==w.TIES['opening_pairs']
        d=replay(wire,w.DECKS,cell,tr,z)
        assert not d['failed'] and not d['bars']
        wrong=replay(wire,w.DECKS,(stop,frame,1-inv),tr)
        for route in ROUTES:
            for typ,expected in [(inv,True),(1-inv,not(wrong['failed'] or wrong['bars']))]:
                m,ans=solve(route,g,links(frame),stop,typ,bar(B,frame),fixed=tr)
                assert m['status']==int(expected)
        out.append(dict(lang=lang,cell=cell,rep=k,redrawn=tries-1,text_tries=draws,
                        lengths=list(sizes_used),truncated_by=over,cut=d['cut'],
                        printed_doubles=len(failures(g,83)),wrong=wrong))
    assert len(out)==48
    return out

def forks():
    out=[]
    for lang,k in it.product(['EN','FI'],range(1,5)):
        r=rng('forks',lang,k)
        src,_=w.book(lang)
        redrawn=0
        xs=[]
        for i in range(2000):
            stop,frame,inv=CELLS[i%len(CELLS)]
            B=w.DECKS[stop]
            z,tries,_=w.internal(w.nc.make_pair(r,src,k),lang,B,frame,r)
            redrawn+=tries-1
            q=masks(stop,inv,80)
            tr,_=uneven(80,r)
            g=w.print_cards(B,frame,z,83,[q[j] for j in tr])
            assert [a==b for a,b in zip(*z)]==[a==b for a,b in zip(*g)]
            v=w.nc.xq([a!=b for a,b in zip(*z)][20:],4)
            assert w.v.fork_length(*g,20,4)==((40,True) if v is None else (v,False))
            xs.append(v or 41)
        out.append(dict(lang=lang,k=k,redrawn=redrawn,n=len(xs),median=statistics.median(xs),
                        le4=sum(v<=4 for v in xs),censored=xs.count(41),same=len(xs)))
    return out

if __name__=='__main__':
    tic=time.process_time()
    start=time.monotonic()
    t=tiny()
    print('tiny',t,flush=True)
    rows=w.inputs()
    practice_rows=practice(rows)
    print('practice',len(practice_rows),'wrong passes',sum(not (x['wrong']['failed'] or x['wrong']['bars']) for x in practice_rows),flush=True)
    f=forks()
    print('forks',f)
    dump('controls.json',dict(tiny=t,practice=practice_rows,forks=f,cpu=time.process_time()-tic,elapsed=time.monotonic()-start))
