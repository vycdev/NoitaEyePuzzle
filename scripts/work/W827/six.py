"""A separate six-mark test with a conditional compatibility check."""
from common827 import load,save,packets,time,ct,I,D,P,L,pack,TMP,tiny,FIELDS
from practice827 import plants
import sys
fn=ct.CDLL(str(TMP/'conditional.dylib')).repair
fn.argtypes=[I,I,P,P,P,P,I,I,I,I,P,D,ct.POINTER(L)]
fn.restype=I
def test(b,s,q,obs,k=6,limit=37,guide=None,seconds=60,cap=5000000,horizon=12):
    fields=FIELDS+['conditional','skipped']
    out=(L*len(fields))()
    start=time.process_time()
    code=fn(len(b),len(obs),b,s,q,pack(obs),k,limit,cap,horizon,guide,seconds,out)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(fields,out)))

def controls():
    st=time.process_time()
    sizes=[]
    for n,t in ((3,3),(4,2)):
        count=passes=skip=0
        for b,s,q,obs,k,limit,want in tiny(n,t,n-1,range(n)):
            z=test(b,s,q,obs,k,limit,horizon=1)
            assert z['code']==want
            skip+=z['skipped']
            count+=1
            passes+=want
        sizes.append([n,t,count,passes,skip])
        print(sizes[-1],flush=True)
    records=[]
    for info,laws,wires,body,y in plants(six=True):
        a=test(*laws,body,guide=y)
        b=test(*laws,[r[:12] for r in body])
        assert a['code']==b['code']==1
        records.append(dict(**info,full=a['splits'],short=b['splits']))
    assert len(records)==48
    save('six_controls',dict(tiny=sizes,practice=records,cpu=time.process_time()-st))
def run(eye):
    assert len(load('six_controls')['practice'])==48
    results={}
    primary=load('decision')
    extra={(a,z['m'],z['f']) for a,items in primary.items() for z in items if z['code']==-1}
    budget=1800 if eye else 600
    for name,laws,wires in packets():
        if (name=='eye')!=eye:continue
        for m,model in enumerate(laws):
            for f in (1,3):
                if not eye and (name,m,f) not in extra and name not in ('label0','head0'):continue
                if budget<1:z=dict(code=-2)
                else:
                    z=test(*model,[w[f:] for w in wires],seconds=budget-0.5)
                    budget-=z['cpu']
                results.setdefault(name,[]).append(dict(m=m,f=f,**z))
                save('six_eye' if eye else 'six_comparisons',results)
                print(name,m,f,z['code'],z.get('splits'),z.get('skipped'),round(budget,2),flush=True)
                if z['code']==1 and eye:return
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='eye':run(True)
    else:
        controls()
        run(False)
