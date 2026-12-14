"""Follow-up 5. Local SD implication for a larger raw-delay menu."""
from orbit import *
SIZE=1<<26
DELTA=83+31*81
def ranklib(name):
    lib=ct.CDLL(str(TMP/(name+'.dylib')))
    lib.load.argtypes=[ct.c_char_p]*3+[ct.c_int]
    lib.scan_block.argtypes=[ct.c_int64,ct.c_int,ct.c_void_p]
    return lib
def prepare(lib,packets):
    assert lib.load(b''.join(flat(rows) for rows in packets),bytes(map(len,packets[0])),flat(SEQ),len(packets))==len(packets)
    return (ct.c_uint64*(18*2*len(packets)))()
def rank(B,rows):
    return [[0]*3+s.sd_trace(B,row[3:],row[2]) for row in rows]

def physical_rank(B,rows):
    return [[0]*3+w.y_sd(B,row,3)[0] for row in rows]

def local(yy,phase,typ):
    mm=list(mask_rows(9,(phase-9)%PERIOD,82,typ,81))
    slots=[]
    for y in yy:
        r=[mask.index(j) for mask,j in zip(mm,y[32:])]
        slots.append([None]*33+[b+(b>a) if a!=b else None for a,b in zip(r,r[1:])])
    passes=0
    for p,a,q,b,n in SEQ:
        z=[(x,y) for x,y in zip(slots[p][a:a+n],slots[q][b:b+n]) if x is not None and y is not None]
        if len(set(z))!=len({x for x,y in z}) or len(set(z))!=len({y for x,y in z}):
            break
        passes+=1
    return slots,passes

def controls():
    t0=time.monotonic()
    lists=[[x for x in range(83) if x!=g] for g in range(83)]
    for prev,r,z in it.product(range(83),range(82),range(82)):
        x=lists[prev][r]
        if r!=z:
            assert lists[x][z]==z+(z>r)
        else:
            assert lists[x][z] in {r,r+1} and lists[x][z]!=x
    libs=[ranklib(k) for k in ('rank','rankcheck')]
    eyes=inputs()
    lens=list(map(len,eyes))
    cases=[]
    seeds=[]
    for idx,(lang,stop,start,typ) in enumerate(it.product(['EN','FI'],STOPS,[1,3],[0,1])):
        B=DECKS[stop]
        r=rng('rank_plant',idx)
        text,_=packet(lang,start,lens,r)
        z,_,_=internal(text,lang,B,start,r)
        for delay in [0,r.randrange(SIZE),SIZE-1]:
            phase=stop+(32-start)*81+delay
            m=list(mask_rows(stop,delay,82,typ,max(lens)-start))
            g=print_cards(B,start,z,82,m)
            wire=[row[:start]+body for row,body in zip(eyes,g)]
            y=rank(B,wire)
            assert y==physical_rank(B,wire)
            slots,passed=local(y,phase,typ)
            assert passed==15
            assert all(B[x]==z[p][j-start] for p,u in enumerate(slots) for j,x in enumerate(u) if x is not None)
            for lib in libs:
                buf=prepare(lib,[y])
                lib.scan_block(phase,1,buf)
                assert split_counts(buf)[typ]==[1]*16+[phase,phase]
            seeds.append(y)
            cases.append([lang,stop,start,typ,delay])
    # Literal seam check on all 34 practice traces, including nonempty layers.
    base=STOPS[0]+31*81
    for lib in libs:
        buf=prepare(lib,seeds[:34])
        lib.scan_block(base,3,buf)
        for j,q in enumerate(split_counts(buf)):
            want=[0]*18
            for phase in range(base,base+3):
                _,m=local(seeds[j//2],phase,j%2)
                for k in range(m+1):want[k]+=1
                for k in range(min(m,2)):want[16+k]+=phase
            assert want==q
    times=[]
    for lib in libs:
        buf=prepare(lib,seeds[:34])
        t=time.process_time()
        for i in range(16):
            lib.scan_block(i*8192,8192,buf)
        times.append((time.process_time()-t)*(SIZE+DELTA)/(16*8192))
        if not len(times)%2:
            assert list(buf)==ref
        else:
            ref=list(buf)
    size=SIZE
    while max(times)*size/SIZE>420:
        size//=2
    assert size==SIZE, 'regenerate final endpoint controls before any smaller run'
    print('timing',times,size,flush=True)
    dump('rank_controls.json',dict(cases=cases,triples=83*82**2,seam=204,projections=times,delays=size,
                                   seconds=time.monotonic()-t0))
def run(name):
    tic=time.monotonic()
    want=json.loads((OUT/'rank_controls.json').read_text())['delays']+DELTA
    eyes=inputs()
    tags=[]; packets=[]
    for tag,rows,dd in list(nulls(eyes))+[('eyes',eyes,DECKS)]:
        for stop in (9,82):
            B=dd[stop]
            tags.append([tag,stop])
            packets.append((rank if name=='rank' else physical_rank)(B,rows))
    lib=ranklib(name)
    buf=prepare(lib,packets)
    n=0
    t=time.process_time()
    while n<want and time.process_time()-t<540:
        size=min(want-n,8192 if name=='rank' else 8011)
        pos=n if name=='rank' else want-n-size
        assert lib.scan_block(pos,size,buf)==size
        n+=size
    totals=split_counts(buf)
    assert all(z[0]==n for z in totals)
    print(name,n,totals[-4:],flush=True)
    dump(name+'.json',dict(tags=tags,order=[i+1 for i in ORDER],count=n,want=want,totals=totals,
                          cpu=time.process_time()-t,wall=time.monotonic()-tic))

if __name__=='__main__':
    if sys.argv[1]=='controls':
        controls()
    else:
        assert sys.argv[1] in ('rank','rankcheck')
        run(sys.argv[1])
