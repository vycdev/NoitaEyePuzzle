"""Descriptive planted return lengths with paired random inputs across laws."""
from common import *

N=2000
U=np.uint8


def sample(lang,k,source):
    book,idx,classes=source
    r=rng('fork:'+lang+':'+str(k))
    A=len(classes[0])
    x=np.array([list(book[j:j+64]) for j in r.choices(idx,k=N)],U)
    alt=x.copy()
    for i in range(N):
        for j in range(20,20+k):
            alt[i,j]=(int(x[i,j])+r.randrange(1,A))%A
    cols=np.array([r.sample(range(82),A) for _ in range(N)],U)
    bits=np.array(r.choices([0,1],k=64*N),U).reshape(N,64)
    return x,alt,cols,bits


def encode(c,x,cols,bits,m):
    r=cols[np.arange(N)[:,None],x]
    b=np.frombuffer(m,U)[x]
    for i in (1,2,3):  # last gather first when mapping a column to a rank
        r[:,i:]=np.array([list(p) for p in c.rows],U)[b[:,:-i]^bits[:,i:],r[:,i:]]
    prev=0 if c.start==1 else c.B.index(5)
    z=np.empty_like(x)
    for t in range(64):
        v=r[:,t]
        prev=v+(v>=prev)
        z[:,t]=prev
    glyph=np.frombuffer(c.B,U)[z]
    for i in (0,1):
        assert glyph[i].tobytes()==physical(c,c.frame(0),x[i],m,cols[i],bits[i])[c.start:]
    return glyph


def main():
    result={}
    for lang,src in books().items():
        for k in range(1,5):
            x,y,cols,free=sample(lang,k,src)
            for c in CELLS:
                fixed=np.broadcast_to(np.frombuffer(ROWS[c.name][1],U),(N,64))
                for j,m in enumerate(src[2]):
                    for arm,bits in [('fixed',fixed),('free',free)]:
                        u=encode(c,x,cols,bits,m)
                        v=encode(c,y,cols,bits,m)
                        same=u==v
                        assert same[:,:20].all() and not same[:,20].any()
                        hit=same[:,20:60]&same[:,21:61]&same[:,22:62]&same[:,23:63]
                        delays=np.where(hit.any(1),hit.argmax(1),40)
                        for i in range(2):
                            assert delays[i]==next((t for t in range(40)
                                                    if all(same[i,20+t:24+t])),40)
                        tag=f'{lang}/{c.name}/{j}/{arm}/{k}'
                        result[tag]=[float(np.median(delays)),int((delays<=4).sum()),
                                     int((delays==40).sum()),np.bincount(delays).tolist()]
            print(lang,k,round(time.process_time(),2),flush=True)
    save('forks',dict(trials=N,columns=['median','within4','censored','hist'],
                      cells=result,cpu_s=time.process_time()))


if __name__=='__main__':
    main()
