"""Look for exactly equal procedural streams, conditional on d=0."""
from ports import get,port_seed
from positions import ref,R,G,P,TARGETS,json,time,collections
from rounding import nearest

def main():
    start=time.monotonic()
    hits=set()
    for name in ['broad','extension','frames','rooms']+(['added_pairs'] if get('extra_lua')['new_pairs'] else []):
        for tag,q,w,x,y,s,d in get(name)['hits']:
            if d==0:hits.add((q,w,x,y))
    for name in ['coupled_pilot','coupled','part_0_96','part_96_128']:
        for q,w,x,y,a,b,s,d in get(name)['hits']:
            if d==0:hits.add((q,w,x,y))
    counts=collections.Counter();same=[]
    for q,w,x,y in sorted(hits):
        counts[q]+=1
        persistent=ref.NativeRng(w,x,y)
        assert persistent.state==TARGETS[q]
        full=True;nr=True;inc=True
        for k in range(82):
            i=82-k
            t=TARGETS[q]*pow(16807,k+1,P)%P
            expected=nearest(i,t)
            persistent.draw(0,i)
            assert t==persistent.state and int(.5+i*(t/P))==expected
            z=ref.step(ref.seed_state(w,x,y+k))
            if k==0:assert z==t
            full&=z==t
            nr&=int(.5+i*(z/P))==expected
            inc&=int((i+1)*(z/P))==expected
        if full or nr or inc:same.append([q,w,x,y,full,nr,inc])
    stats=dict(tests=len(hits),counts=[counts[q] for q in range(10)],matches=same,seconds=time.monotonic()-start)
    print(stats)
    (R/'procedural.json').write_text(json.dumps(stats,indent=1)+'\n')
if __name__=='__main__':main()
