"""Follow-up 1. Unlimited bank, still forbidden to land in that bank."""
from common827 import load,save,packets,time,ct,I,D,P,L,pack,TMP,tiny,old
from practice827 import plants
front=ct.CDLL(str(TMP/'front.dylib')).frontier
front.argtypes=[I]*4+[P]*5+[D,ct.POINTER(L)]
front.restype=I
def test(b,s,q,obs,k,cap=5000000,guide=None,seconds=60):
    fields='best splits dead mark pair visits other forced used bank'.split()
    out=(L*len(fields))()
    start=time.process_time()
    code=front(len(b),len(obs),k,cap,b,s,q,pack(obs),guide,seconds,out)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(fields,out)))

def controls():
    st=time.process_time()
    sizes=[]
    limited=False
    for n,t in ((3,3),(4,2)):
        count=passes=0
        # A printed card can't escape a full deck of readers. n-1 suffices.
        for b,s,q,obs,k,limit,want in tiny(n,t,n-1,range(n)):
            z=test(b,s,q,obs,k)
            assert z['code']==want
            if not want:
                boundary=z['best']
                for cut,expected in [(boundary+1,0),(boundary,1)]:
                    if cut in (0,t):continue
                    assert old.solve(b,s,q,[r[:cut] for r in obs],0,k,n)[0]==expected
            if z['splits'] and not limited:
                assert test(b,s,q,obs,k,cap=0)['code']==-1
                limited=True
            count+=1
            passes+=want
        sizes.append([n,t,count,passes])
        print(sizes[-1],flush=True)
    total=0
    for info,laws,wires,body,y in plants():
        a=test(*laws,body,info['k'],guide=y)
        b=test(*laws,[r[:12] for r in body],info['k'])
        assert a['best']==max(map(len,body)) and a['code']==b['code']==1
        total+=1
    assert total==48 and limited
    save('front_controls',dict(tiny=sizes,practice=total,cpu=time.process_time()-st))

def run():
    assert load('front_controls')['practice']==48
    base=load('first')['packets']
    results={}
    allowance=600
    for name,laws,wires in packets():
        if name=='eye':allowance=1800
        rows=results[name]=[]
        for cell in base[name]['cells']:
            m,f=cell['m'],cell['f']
            if cell['replay'] is not None:
                # Earlier chronological proof for these cells. A first
                # size rejection would require a new unbounded proof.
                assert cell['old'][3]==0
                rows.append(dict(m=m,f=f,old=True,code=0,best=cell['old'][6]))
                continue
            if allowance<1:z=dict(code=-2)
            else:
                obs=[w[f:f+24] for w in wires]
                z=test(*laws[m],obs,5,seconds=allowance-0.5)
                allowance-=z['cpu']
            rows.append(dict(m=m,f=f,**z))
            print(name,m,f,z['code'],z.get('best'),z.get('splits'),round(allowance,2),flush=True)
            save('front',results)
        save('front',results)
if __name__=='__main__':
    controls()
    run()
