"""Finite singular-carry controls for the converse certificate."""
import subprocess,time
from draws import *
from ablate import masked
from price import CAPS,SIZES


def step(pair,mode,z,x,y):
    a,b=pair
    r=(x+(z if mode==1 else 0)+a*(y+(z if mode==2 else 0)))%82
    return r,(y+(z if mode==2 else 0)+b*r)%82


def main():
    start=time.process_time()
    rng=rng_for('W662','singular')
    text=[rng.randrange(29) if i<9 or i%11==0 else 0 for i in range(116)]
    raw=' '.join(map(str,[0,17,len(text),*text]))+'\n'
    results=[]
    cpu=[]
    for args in ([],['reverse']):
        d=subprocess.check_output([str(BULK/'converse')]+args,input=raw,text=True).splitlines()
        cpu.append(float(d.pop()))
        results.append([list(map(int,t.split()[:7])) for t in d[::4]])
    assert results[0]==results[1]
    classes=[(p,mode,t) for p in running.PAIRS for mode in range(3)
             for t in range(1,17 if mode==2 else 9) if mode!=2 or t!=p[1]]
    assert len(classes)==len(results[0])
    hist={}
    checks=0
    for p in running.PAIRS:
        c=1+p[0]*p[1]
        image={c*x%82 for x in range(82)}
        assert {c*x%82 for x in image}==image
        hist[str(len(image))]=hist.get(str(len(image)),0)+1
        for mode in (1,2):
            for parity in (0,1):
                prev=set(range(82))
                for i in range(parity,len(text)-3,2):
                    def after(values):
                        return {step(p,mode,z,*text[i:i+2])[mode-1] for z in values}
                    reachable=after(prev)
                    assert reachable==after(range(82))
                    # Both second outputs depend only on this one active rank.
                    assert {step(p,mode,z,*text[i+2:i+4]) for z in reachable}=={
                        step(p,mode,z,*text[i+2:i+4]) for z in after(range(82))}
                    checks+=1
                    prev=reachable
    chosen=[]
    for idx,(p,mode,t) in enumerate(classes):
        if p not in [(1,1),(5,8),(2,1)] or t not in [1,8,10,14]:
            continue
        alt=(p[0],t) if t<=8 else (t-8,p[1])
        best=list(CAPS)
        for i in range(len(text)-71):
            body=text[i:i+(len(text)-i)//2*2]
            for z in range(82 if mode else 1):
                prefix=[z,0] if mode==1 else [0,z]
                head=running.restore(prefix,p)
                wire=masked(head+body,p,mode,False)
                assert wire[:2]==prefix
                plain=audit.scan(wire,*alt,True)[6:]
                bad=[x>=29 for x in plain[int(t<=8)::2]]
                for k,L in enumerate(SIZES):
                    if len(body)>=2*L:
                        best[k]=min(best[k],sum(x or y for x,y in zip(bad[:L-3],bad[1:L-2])))
        assert best==results[0][idx],(idx,best,results[0][idx])
        chosen.append((idx,best))
    print(hist,checks,len(chosen))
    write(OUT/'images.json',dict(cpu=cpu,python=time.process_time()-start,hist=hist,
                                    images=checks,examples=chosen))


if __name__=='__main__':
    main()
