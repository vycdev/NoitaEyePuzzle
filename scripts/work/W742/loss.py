"""Conservative lower bounds on paired Hamming distances, with free selectors."""
from common import *
import random
from collections import Counter
import itertools

c=C.CDLL(str(TMP/'loss.so'))
c.loss.argtypes=[I,V,V,V,V,V,I,I,V,V,C.c_double]
c.loss.restype=I


def run(src,idx,L,R,mode,seconds):
    hist=(C.c_uint64*256)()
    summary=(I*4)()
    z=c.loss(len(idx),idx.buffer_info()[0],src,L.k,L.y,R.y,mode,2000000,hist,summary,seconds)
    if z<0:raise RuntimeError(z)
    def bins(i,n):return {j:v for j,v in enumerate(hist[i:i+n]) if v}
    return dict(left=bins(0,64),right=bins(64,64),joint=bins(128,128),
                tests=summary[0],unexamined_sum=summary[1],examined_bound=summary[2],bound=summary[3])


def votes(p,s):
    hist={}
    for x,a,b,q in p.events(s):
        hist.setdefault(b,Counter())[x]+=1
    return sum(sum(z.values())-max(z.values()) for z in hist.values())


def tiny(rng):
    ct=0
    for _ in range(64):
        n=5;A=3;t=6
        k=bytes(rng.randrange(n) for _ in range(t))
        y=bytes(rng.randrange(n) for _ in range(t))
        p=Packet(n,A,k,y,bytes(t*(n+1)))
        book=list(range(A))+[rng.randrange(A) for _ in range(n-A)]
        rng.shuffle(book)
        prev=0;txt=[]
        for a,b in zip(k,y):
            prev=book[(a+b+prev)%n]
            txt.append(prev)
        for word in itertools.product(range(A),repeat=t):
            assert votes(p,word)<=2*sum(x!=v for x,v in zip(txt,word))
            ct+=1
    return ct


def main():
    rng=random.Random(742);ct=tiny(rng)
    wires,_=inputs()
    rows=[];cpu=[0.,0.]
    for st in settings():
        if st.sel!='key':continue
        src,idx,_=source(st.lang)
        st.book=''.join(rng.sample(st.book,len(st.book)))
        i=rng.choice(idx);seq=src[i:i+64]
        g=W.encode(st,''.join(st.alpha[x] for x in seq))
        noise=bytearray(seq)
        for j in rng.sample(range(64),8):noise[j]=(1+noise[j])%len(st.alpha)
        p=packet(st,g)
        test=run(bytes(noise),array.array('i',[0]),p,p,0,10)
        D=votes(p,noise)
        assert D<=16 and test['left']=={D:1} and test['joint']=={2*D:1} and test['bound']<=16
        res=[]
        for mode in (0,1):
            at=time.process_time()
            left,right=[packet(st,w[st.start:st.start+64],mode) for w in wires]
            res.append(run(src,idx,left,right,mode,1500-cpu[mode]))
            cpu[mode]+=time.process_time()-at
        assert res[0]==res[1]
        rows.append(dict(cell=label(st),**res[0]))
        if len(rows)%4==0:print(len(rows),cpu,res[0]['bound'],flush=True)
    save('loss.json',dict(tiny=ct,plants=len(rows),cpu=cpu,cells=rows))
    print(Counter(r['bound'] for r in rows))


if __name__=='__main__':main()
