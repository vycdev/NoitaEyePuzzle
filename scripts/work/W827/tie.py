"""Exact decision at the remaining tied prefix. No larger prefixes used."""
from common827 import load,save,time,W,ct,I,D,P,L,pack,TMP,tiny
from practice827 import plants
fn=ct.CDLL(str(TMP/'tie.dylib')).frontier
fn.argtypes=[I]*4+[P]*5+[D,ct.POINTER(L)]
fn.restype=I
def test(b,s,q,obs,k,cap=5000000,guide=None,seconds=60):
    fields='length splits dead mark pair visits other forced used bank terminals alternatives batches largest'.split()
    out=(L*len(fields))()
    start=time.process_time()
    code=fn(len(b),len(obs),k,cap,b,s,q,pack(obs),guide,seconds,out)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(fields,out)))

def controls():
    st=time.process_time()
    sizes=[]
    for n,t in ((3,3),(4,2)):
        count=passes=term=bits=0
        for b,s,q,obs,k,limit,want in tiny(n,t,n-1,range(n)):
            z=test(b,s,q,obs,k)
            assert z['code']==want
            term+=z['terminals'];bits+=z['alternatives']
            count+=1
            passes+=want
        sizes.append([n,t,count,passes,term,bits])
        print(sizes[-1],flush=True)
    total=0
    for info,laws,wires,body,y in plants():
        a=test(*laws,body,info['k'],guide=y)
        b=test(*laws,[r[:12] for r in body],info['k'])
        assert a['code']==b['code']==1
        total+=1
    assert total==48
    save('tie_controls',dict(tiny=sizes,practice=total,cpu=time.process_time()-st))
def main():
    controls()
    ref=load('refine')['22241']
    assert [(z['m'],z['f']) for z in ref['checks'] if z['code']]==[(3,1)]
    w=[r[1:n+1] for n,r in zip(ref['plan'],W.eyes()[0])]
    assert sum(map(len,w))==37
    z=test(*W.deals()[3],w,5,seconds=1799)
    print(z,flush=True)
    save('tie',dict(plan=ref['plan'],m=3,f=1,**z))
if __name__=='__main__':main()
