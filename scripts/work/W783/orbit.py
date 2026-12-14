"""Follow-up 2. Compare two exhaustive traversals and qualify phase and seams."""
from core import *
import math
import time

ORDER = sorted(range(15),key=lambda j:-SPANS[j][-1])
assert ORDER[:2]==[13,14]
SEQ = [SPANS[i] for i in ORDER]
P=l.P
PERIOD=P-1
BLOCK=82*1024
def route(key):
    lib=ct.CDLL(str(TMP/(key+'.dylib')))
    lib.load.argtypes=[ct.c_char_p]*3+[ct.c_int]
    lib.scan_block.argtypes=[ct.c_int64,ct.c_int,ct.c_int,ct.c_void_p]
    return lib
def setup(lib,packets):
    assert lib.load(b''.join(flat(rows) for rows in packets),bytes(map(len,packets[0])),flat(SEQ),len(packets))==len(packets)
    return (ct.c_uint64*(18*3*len(packets)))()
def split_counts(q):
    return [list(q[i:i+18]) for i in range(0,len(q),18)]
def check_order():
    assert not any(P%d==0 for d in range(2,math.isqrt(P)+1))
    primes=[2,3,7,11,31,151,331]
    assert 3*math.prod(primes)==PERIOD
    assert l.G*1407677000%P==1
    assert pow(l.G,PERIOD,P)==1
    return {p:pow(l.G,PERIOD//p,P) for p in primes}

def controls():
    tic=time.monotonic()
    order=check_order()
    assert 1 not in order.values()
    libs=[route(k) for k in ('orbit','verify')]
    eyes=inputs()
    lengths=list(map(len,eyes))
    cases=[]
    practice=[]
    for idx,(lang,typ,start,stop) in enumerate(it.product(['EN','FI'],range(3),[1,3],STOPS)):
        r=rng('orbit',idx)
        B=DECKS[stop]
        texts,_=packet(lang,start,lengths,r)
        z,_,_=internal(texts,lang,B,start,r)
        phase=[0,PERIOD-1,PERIOD-41,4097,81,82,r.randrange(PERIOD)][idx%7]
        d=(phase-stop-(33-start)*82)%PERIOD
        m=list(mask_rows(stop,d,83,typ,max(lengths)-start))
        g=print_cards(B,start,z,83,m)
        rows=[head[:start]+body for head,body in zip(eyes,g)]
        assert undo(B,start,g,83,m)==z
        assert not any(conflicts(z,start))
        for lib in libs:
            q=setup(lib,[rows])
            lib.scan_block(phase,1,7,q)
            result=split_counts(q)[typ]
            assert result[:16]==[1]*16 and result[16:]==[phase,phase]
        cases.append([lang,typ,start,stop,phase])
        practice.append(rows)
    # Test all phases in a seam block against the unabridged inverse masks,
    # including nontrivial legal and illegal stretches.
    seam=PERIOD-41
    panels=practice[0]
    expected=[[0]*18 for _ in range(3)]
    for typ in range(3):
        q=expected[typ]
        for j in range(86):
            phase=(seam+j)%PERIOD
            d=(phase-9-32*82)%PERIOD
            masks=list(mask_rows(9,d,83,typ,max(lengths)-1))
            z=undo(DECKS[9],1,[row[1:] for row in panels],83,masks)
            q[0]+=1
            for i,(p,a,k,b,n) in enumerate(SEQ):
                if v.sigma_extent(z[p][a-1:a+n-1],z[k][b-1:b+n-1],0)['L']!=n:
                    break
                q[i+1]+=1
                if i<2:q[16+i]+=phase
    for lib in libs:
        q=setup(lib,[panels])
        lib.scan_block(seam,86,7,q)
        assert split_counts(q)==expected
    times={}
    for k,lib in zip(['orbit','verify'],libs):
        q=setup(lib,practice[:9])
        t=time.process_time()
        for i in range(8):
            lib.scan_block(i*BLOCK,BLOCK,7,q)
        times[k]=(time.process_time()-t)*PERIOD/(8*BLOCK)
        rows=split_counts(q)
        if k=='orbit':base=rows
        else:assert rows==base
        print(k,'projected',times[k],flush=True)
    mask=7 if max(times.values())<3300 else 3
    dump('orbit_controls.json',dict(order=order,cases=cases,seam=expected,projected=times,mode=mask,
                                   seconds=time.monotonic()-tic))

def run(key):
    settings=json.loads((OUT/'orbit_controls.json').read_text())
    mode=settings['mode']
    eyes=inputs()
    relabel=list(nulls(eyes))
    assert all(flat(g)==flat(eyes) for _,g,_ in relabel[8:])
    packets=[g for _,g,_ in relabel[:8]]+[eyes]
    lib=route(key)
    counts=setup(lib,packets)
    t0=time.process_time()
    start=time.monotonic()
    done=0
    batch=BLOCK if key=='orbit' else BLOCK-19
    while done<PERIOD and time.process_time()-t0<3600:
        n=min(batch,PERIOD-done)
        first=done if key=='orbit' else PERIOD-done-n
        assert lib.scan_block(first,n,mode,counts)==n
        prev=done
        done+=n
        if prev//100000000 < done//100000000:
            print(key,done,round(time.process_time()-t0,3),flush=True)
    cols=split_counts(counts)
    assert all(q[0]==done for j,q in enumerate(cols) if mode>>(j%3)&1)
    data=dict(order=[i+1 for i in ORDER],count=done,packet_order=[k for k,_,_ in relabel[:8]]+['eyes'],
              schedules=TYPES[:3],mode=mode,totals=cols,block=batch,
              cpu=time.process_time()-t0,wall=time.monotonic()-start)
    dump(key+'.json',data)
    print(key,done,cols[-3:],flush=True)

if __name__=='__main__':
    if sys.argv[1]=='controls':
        controls()
    else:
        assert sys.argv[1] in ('orbit','verify')
        run(sys.argv[1])
