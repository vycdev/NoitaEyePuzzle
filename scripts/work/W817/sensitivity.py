"""Supplied text controls for the order-free certificates. No Eye strings."""
from howell import *
import time


def decision(a,ts,ws,extra):
    if len(ts)==2:
        offsets=[(0,len(ts[0]))]
    else:
        offsets=[0]
    book=b''.join(ts)
    if screen(a,book,offsets,ws)[0][0]>0:
        return 'integer'
    if crt(a,book,offsets,ws)[0]:
        return 'crt'
    if len(ts)==1 and extra and close(a,ts[0],ws[0],False)[1]==0:
        return 'modular'
    return 'no_proof'


def cases(rand,a,book,starts,j):
    n1,n2=(98,118) if j%2==0 else (96,116)
    i,k=rand.sample(starts,2)
    x,y=book[i:i+n1],book[k:k+n2]
    while True:
        m=Rings(bytes(rand.sample(range(83),83)),bytes(rand.sample(range(83),83)))
        if 83-len(m.c)>=a:
            break
    key=m.draw(rand,a)
    u,v=[physical(m,t,key) for t in (x,y)]
    assert [u,v]==[m.emit(t,key) for t in (x,y)]
    lut=bytes(rand.sample(range(a),a)).ljust(256,b'\0')
    t=rand.randrange(64)
    changed=y[:t]+bytes([(y[t]+rand.randrange(1,a))%a])+y[t+1:]
    while True:
        o=rand.choice(starts)
        z=book[o:o+n2]
        if z[:64]!=y[:64]:
            break
    for label,l,r in [('true',x,y),('renamed',x.translate(lut),y.translate(lut)),
                      ('one_change',x,changed),('unrelated',x,z)]:
        for mode,ts,ws in [('E4_64',[r[:64]],[v[:64]]),('pair64',[l[:64],r[:64]],[u[:64],v[:64]]),
                           ('E4_all',[r],[v])]:
            genuine=label in ('true','renamed')
            result=decision(a,ts,ws,not genuine or j<100)
            assert not genuine or result=='no_proof'
            yield label+'_'+mode,result


def main():
    start=time.process_time()
    data={}
    for a,(book,starts,_) in books().items():
        rand=rng(('sensitivity',a))
        L=[o for o in starts if o+118<=len(book)]
        results={}
        for j in range(2000):
            assert time.process_time()-start<420
            for key,code in cases(rand,a,book,L,j):
                results.setdefault(key,Counter())[code]+=1
            if (j+1)%500==0:
                print(a,j+1,round(time.process_time()-start,3),flush=True)
        data[a]=results
        print({k:v for k,v in results.items() if not k.startswith(('true','renamed'))},flush=True)
    save('sensitivity.json',dict(cpu=time.process_time()-start,rows=data))


if __name__=='__main__':
    main()
