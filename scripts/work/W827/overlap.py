"""A single common reader/landing slot permitted, at most five marks."""
from common827 import load,save,time,W,ct,I,D,P,L,pack,TMP,it,packets
from practice827 import plants
import sys
fn=ct.CDLL(str(TMP/'overlap.dylib')).frontier
fn.argtypes=[I]*4+[P]*5+[D,ct.POINTER(L)]
fn.restype=I
def test(b,s,q,obs,k,cap=5000000,guide=None,seconds=60):
    fields='length splits dead mark pair visits other forced used bank terminals alternatives batches largest'.split()
    out=(L*len(fields))()
    start=time.process_time()
    code=fn(len(b),len(obs),k,cap,b,s,q,pack(obs),guide,seconds,out)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(fields,out)))

def tiny(n,T):
    b=bytes(range(n))
    choices=list(map(bytes,it.product(b,repeat=T)))
    subsets=[bin(i).count('1') for i in range(1<<n)]
    tables=list(it.product(b,repeat=n))
    good=total=term=0
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        least={}
        for y in tables:
            k=sum(i!=j for i,j in zip(y,q))
            labels=[]
            for w in choices:
                used=lands=0
                d=b
                for g in w:
                    r=d.index(g)
                    used|=1<<r
                    d=[d[i] for i in s]
                    d[q[r]],d[y[r]]=d[y[r]],d[q[r]]
                    lands|=1<<d.index(g)
                if subsets[used&lands]<=1:labels.append((w,used,lands))
            for w,a,l in labels:
                for v,c,m in labels:
                    if subsets[(a|c)&(l|m)]<=1 and k<least.get((w,v),n+1):
                        least[w,v]=k
        for obs in it.product(choices,repeat=2):
            for k in range(n+1):
                z=test(b,s,q,obs,k)
                assert z['code']==int(least.get(obs,n+1)<=k),(s,q,obs,k,z)
                good+=z['code'];total+=1;term+=z['terminals']
    return [n,T,total,good,term]

def controls():
    st=time.process_time()
    sizes=[]
    for n,t in ((3,3),(4,2)):
        sizes.append(tiny(n,t))
        print(sizes[-1],flush=True)
    total=0
    for info,laws,wires,body,y in plants():
        a=test(*laws,body,info['k'],guide=y)
        b=test(*laws,[r[:12] for r in body],info['k'])
        assert a['code']==b['code']==1
        total+=1
    assert total==48
    forced=[]
    for b,s,q in W.deals():
        # Consecutive slots in the movement cycle as independent first reads.
        # With no changes their landings overlap in one slot or two.
        for r in range(83):
            seq=[r]
            for _ in range(3):seq.append(s.index(seq[-1]))
            if len(set(seq))==4:break
        else:raise AssertionError
        words=[bytes([b[v]]) for v in seq[:3]]
        assert test(b,s,q,words[:2],0)['code']==1
        assert test(b,s,q,words,0)['code']==0
        forced.append(seq)
    save('overlap_controls',dict(tiny=sizes,practice=total,deliberate=forced,cpu=time.process_time()-st))
def main(eye):
    if not eye:controls()
    assert load('overlap_controls')['practice']==48
    result={}
    budget=1800 if eye else 600
    for name,laws,wires in packets():
        if name not in (['eye'] if eye else ['label0','head0']):continue
        for m,model in enumerate(laws):
            for f in (1,3):
                if budget<1:z=dict(code=-2)
                else:
                    z=test(*model,[w[f:] for w in wires],5,seconds=budget-0.5)
                    budget-=z['cpu']
                result.setdefault(name,[]).append(dict(m=m,f=f,**z))
                save('overlap_eye' if eye else 'overlap_comparisons',result)
                print(name,m,f,z['code'],z.get('splits'),z.get('alternatives'),round(budget,2),flush=True)
                if z['code']==1 and eye:return
if __name__=='__main__':main(len(sys.argv)>1 and sys.argv[1]=='eye')
