"""Follow-up 4. In-place list shuffles and a draw for the last singleton."""
from controls import stats,summary
from screen import *
SCHEDULES=['R','RI','W+','I+','C+','CI+','R+','RI+']
MORE=list(it.product(STOPS,(1,3),(82,83),range(4,12)))

def literal(stop,width,typ,delay,n):
    # Simulate the in-place shuffle directly with list swaps on last round's list.
    state=STATES[STOPS.index(stop)]*pow(16807,delay,l.P)%l.P
    m=list(range(width))
    rows=[]
    for _ in range(n):
        q=m[:] if typ in [4,5,10,11] else list(range(width))
        for i in range(width-1,0,-1):
            state,j=l.draw(state,i+1)
            q[i],q[j]=q[j],q[i]
        if typ>=6:
            state,j=l.draw(state,1)
            assert j==0
        m=[q[x] for x in m] if typ in (8,9) else q
        rows.append([m.index(y) for y in range(width)] if typ%2 else m)
    return rows

def confirm(lib,eyes):
    rec=[]
    size=list(map(len,eyes))
    for lang in ['EN','FI']:
        for idx,(stop,start,width,typ) in enumerate(MORE):
            r=rng('extra',lang,idx)
            d=[4095,0,r.randrange(1,4095)][(idx+(lang=='FI'))%3]
            B=DECKS[stop]
            plain,_=packet(lang,start,size,r)
            z,tries,_=internal(plain,lang,B,start,r)
            masks=literal(stop,width,typ,d,max(size)-start)
            g=print_cards(B,start,z,width,masks)
            wire=[row[:start]+part for row,part in zip(eyes,g)]
            tests=[]
            for shift in range(2):
                new=(d+shift)%4096
                raw=(ct.c_ushort*36)()
                buf=ct.create_string_buffer(sum(size))
                assert lib.scan(stop,start,width,typ,new,1,bytes(B),bytes(size),flat(wire),raw,buf)==1
                mm=literal(stop,width,typ,new,max(size)-start)
                cards=undo(B,start,g,width,mm)
                assert print_cards(B,start,cards,width,mm)==g
                assert flat([row[:start]+a for row,a in zip(eyes,cards)])==buf.raw
                counts,bad=stats(cards,start,s.first_prev(B,start))
                assert counts==list(raw)[6:] and bad==raw[0]
                if not shift:
                    assert cards==z and not any(raw)
                tests.append([bad,sum(counts)])
            rec.append([lang,stop,start,width,SCHEDULES[typ-4],d,tries,*tests])
    return rec

def extra_forks(lib):
    result=[]
    menu=list(it.product(STOPS,(1,3),range(4,12)))
    for lang,k in it.product(['EN','FI'],range(1,5)):
        text,_=book(lang)
        r=rng('extra_fork',lang,k)
        h={82:Counter(),83:Counter()}
        for i in range(2000):
            stop,start,typ=menu[i%len(menu)]
            B=DECKS[stop]
            pair,_,_=internal(nc.make_pair(r,text,k),lang,B,start,r)
            d=r.randrange(4096)
            for width in [82,83]:
                buf=ct.create_string_buffer(160)
                lib.fork(stop,start,width,typ,d,bytes(B),flat(pair),buf)
                a,b=buf.raw[:80],buf.raw[80:]
                assert a[:20]==b[:20] and a[20]!=b[20]
                x=nc.xq([g!=j for g,j in zip(a[20:],b[20:])],4)
                assert (v.fork_length(a,b,20,4)==((40,True) if x is None else (x,False)))
                if width==83:
                    assert [g==j for g,j in zip(a,b)]==[g==j for g,j in zip(*pair)]
                h[width][x or 41]+=1
        result.append([lang,k,summary(h[82]),summary(h[83])])
    return result

def decide(lib,tag,rows,dd):
    tic=time.monotonic()
    report=[]
    for setting in MORE:
        stop,start,width,typ=setting
        raw=group(lib,rows,dd[stop],setting)
        assert raw is not None
        legal=fit=copies=0
        lows=10000
        first=Counter()
        for bad,where,idx,j,i,side,*pairs in RECORD.iter_unpack(raw):
            legal+=not bad
            copies+=not idx
            fit+=not bad and not idx
            lows=min(lows,sum(pairs))
            first[idx]+=1
        report.append([stop,start,width,SCHEDULES[typ-4],legal,copies,fit,lows,first])
    print(tag,round(time.monotonic()-tic,2),sum(z[5] for z in report),sum(z[6] for z in report),flush=True)
    return dict(tag=tag,cells=report,seconds=time.monotonic()-tic)

if __name__=='__main__':
    tic=time.monotonic()
    lib=native('orders')
    rows=inputs()
    cases=confirm(lib,rows)
    checks=extra_forks(lib)
    t1=time.monotonic()
    print(len(cases),'extra practice',round(t1-tic,2),flush=True)
    packets=[decide(lib,*u) for u in nulls(rows)]
    packets.append(decide(lib,'eyes',rows,DECKS))
    dump('orders.json',dict(controls=cases,forks=checks,packets=packets,
        fields='stop frame width type legal copies_only pass min_pairs first_failure'.split(),
        seconds_controls=t1-tic,seconds=time.monotonic()-tic))
