"""The large-delay extension. Keep only counts, chunk digests and checks."""
from delays import *

END=2**19

def phases(h,inv,lo,hi):
    return [(s,f,h+82*f-s) for s,f,t in CELLS if t==inv and lo<=h+82*f-s<hi]

def plants():
    tic=time.process_time()
    rows=w.inputs()
    out=[]
    for lang,cell,k in it.product(['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('upper',lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        d=END-1 if k else r.randrange(4096,END)
        texts,_=w.packet(lang,frame,list(map(len,rows)),r)
        z,num,_=w.internal(texts,lang,B,frame,r)
        h=max(map(len,z))
        tr,_=uneven(h,r)
        full=masks(stop+d,inv,h)
        g=w.print_cards(B,frame,z,83,[full[i] for i in tr])
        wire=[a[:frame]+b for a,b in zip(rows,g)]
        spans=all_runs(frame)
        for route in FAST:
            m,_=solve(route,g,spans,stop+d,inv,bar(B,frame),fixed=tr)
            assert m['status']==1
        replay_delay(wire,w.DECKS,stop,frame,d,inv,tr,spans,True,z)
        out.append([lang,*cell,d,num-1])
    dump('upper_controls.json',dict(plants=out,cpu=time.process_time()-tic))

def restrict(aliases,entry,lo,hi):
    v=[entry[0],entry[1],0]
    idx=0
    for i,(_,_,d) in enumerate(aliases):
        if lo<=d<hi:
            v[2]|=((entry[2]>>i)&1)<<idx
            idx+=1
    assert idx
    return v

def block(route,packet,left,right,deadline,low,heads=None,record=None):
    tag,rows,decks=packet
    tic=time.process_time()
    hits=[0,0,0]
    digest=hashlib.sha256()
    n=literal=0
    for h in range(left,right):
        for inv in [0,1]:
            aliases=phases(h,inv,low,END)
            assert aliases
            left_cpu=deadline-time.process_time()
            if left_cpu<.2:raise TimeoutError
            # Copy tests are shared by all aliases. Check every publication
            # stop and frame when restoring the bar. No retained schedule.
            use_heads=heads if h>=END-2048-237 else None
            v=one(route,rows,decks,(h,inv),aliases,min(8,left_cpu),use_heads)
            if record is not None:
                if h<=4096:record[0].append(restrict(aliases,v,0,4096))
                if h>=END-2048-237:record[1].append(restrict(aliases,v,END-2048,END))
            digest.update(bytes(v))
            n+=1
            literal+=len(aliases)
            hits[0]+=v[0];hits[1]+=v[1];hits[2]+=bin(v[2]).count('1')
    return dict(range=[left,right],distinct=n,declared=literal,hits=hits,sha256=digest.hexdigest(),
                cpu=time.process_time()-tic)

def main(route):
    assert route in FAST and (OUT/'upper_controls.json').exists()
    data=packets()
    lib(route)
    # The upper control band is evaluated separately, so only its
    # declarations contribute to deck-head counts, even at the seam.
    heads=Heads(data[8:16])
    start=time.monotonic()
    null=[]
    chunks=[]
    bands=[[],[]]
    out={}
    try:
        until=time.process_time()+40
        for packet in data[:8]+data[-1:]:
            b=block(route,packet,END-2048-237,END+1,until,END-2048,
                    heads if packet[0]=='eyes' else None)
            assert b['declared']==2048*12
            null.append(dict(tag=packet[0],**b))
        out['band_checked']=True
    except TimeoutError:
        out['band_checked']=False
    print(route,'band',[b['hits'] for b in null],flush=True)
    total=Counter()
    until=time.process_time()+1000
    old=json.loads((OUT/('delay_'+route+'.json')).read_text())['packets'][-1]
    try:
        starts=[-237]+list(range(0,END,8192))+[END+1]
        for lo,hi in zip(starts,starts[1:]):
            b=block(route,data[-1],lo,hi,until,0,record=bands)
            chunks.append(b)
            for i,n in enumerate(b['hits']):total[i]+=n
            if lo==0:
                assert hashlib.sha256(str(bands[0]).encode()).hexdigest()==old['sha256']
            if hi%32768==0 or hi==END+1:
                print(route,hi,dict(total),round(time.process_time()-until+1000,3),flush=True)
        assert sum(b['declared'] for b in chunks)==END*12
        if out['band_checked']:
            assert hashlib.sha256(b''.join(bytes(v) for v in bands[1])).hexdigest()==null[-1]['sha256']
        out['complete']=True
    except TimeoutError:
        out['complete']=False
    out.update(heads={tag:heads.passes[tag] for tag,_,_ in heads},band=null,totals=total,
               chunks=chunks,elapsed=time.monotonic()-start)
    dump('wide_'+route+'.json',out)
if __name__=='__main__':
    if sys.argv[1]=='controls':plants()
    else:main(sys.argv[1])
