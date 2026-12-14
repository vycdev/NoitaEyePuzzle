"""One error every thirteen ticks, selected source varies on that phase only."""
from draws import *
import time

def choices(a,b,e):
    route={}
    while e not in route:
        if e==0:return {}
        valid=[x for x in range(26) if (x+a)%13 and ((x+e)%82+a)%13]
        route[e]=min(valid,key=lambda x:(x+e)%82)
        e=(-b*e)%82
    return route

def witness(a,b,e,route):
    # find a legal physical substitution which changes just one index
    c=12-a
    key=[a,b,0]
    for t in range(14,97):
        src=[c]*1300
        alt=src[:]
        v=e
        for i in range(t-1,len(src),13):
            src[i]=route[v]
            alt[i]=(src[i]+v)%82
            v=(-b*v)%82
        left,right=emit([[0]+src,[0]+alt],key)
        if hamming([left],[right])!=1:continue
        assert hamming(running.ranks([left]),running.ranks([right]))==1
        assert right[t]!=left[t]
        assert audit.invert([left,right],key)==[[0]+src,[0]+alt]
        assert audit.forward([[0]+src,[0]+alt],key)==[left,right]
        # Complete with alphabetic panels, using the same key.
        for r in range(256):
            g=rng_for('W646','complete',a,b,r)
            rows=[[0]+[g.randrange(26) for _ in range(n-1)] for n in LENGTHS]
            rows[4]=[0]+src[:135]
            w=emit(rows,key)
            if not samples.full(w):continue
            u=[row[:] for row in w]
            u[4]=right[:136]
            if not samples.full(u):continue
            rows2=[row[:] for row in rows]
            rows2[4]=[0]+alt[:135]
            for text,wire in [(rows,w),(rows2,u)]:
                packet_shape(wire)
                assert audit.forward(text,key)==wire and audit.invert(wire,key)==text
                assert emit(text,key)==wire
            assert hamming(w,u)==1
            return dict(t=t,e=e,old=left[t],new=right[t],completion=r,
                        route=list(route.items()),peak=max(alt))
    return None

start=time.process_time()
rows=[]
for a,b in running.PAIRS:
    candidates=[]
    for e in range(1,82):
        route=choices(a,b,e)
        if route:
            peak=max((x+v)%82 for v,x in route.items())
            candidates.append((peak,e,route))
    for peak,e,route in sorted(candidates):
        example=witness(a,b,e,route)
        if example:break
    assert example
    rows.append(dict(a=a,b=b,total=len(candidates),en=sum(m<26 for m,_,_ in candidates),
                     fi=sum(m<29 for m,_,_ in candidates),example=example))
print([(r['b'],r['total'],r['en'],r['fi'],r['example']['peak']) for r in rows[:8]])
write(OUT/'variable.json',dict(cpu=time.process_time()-start,rows=rows))
