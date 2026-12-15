"""Check the unlimited-bank extension by propagating all last partners at once."""
from common827 import load,save,packets,time,ct,I,D,P,L,pack,TMP,tiny,FIELDS
from practice827 import plants
fn=ct.CDLL(str(TMP/'last.dylib')).repair
fn.argtypes=[I,I,P,P,P,P,I,I,I,I,P,D,ct.POINTER(L)]
fn.restype=I
def test(b,s,q,obs,k,guide=None,seconds=60,cap=5000000,horizon=12):
    fields=FIELDS+['conditional','skipped','last_rows','partners','planes']
    out=(L*len(fields))()
    start=time.process_time()
    code=fn(len(b),len(obs),b,s,q,pack(obs),k,len(b),cap,horizon,guide,seconds,out)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(fields,out)))

def controls():
    st=time.process_time()
    sizes=[]
    for n,t in ((3,3),(4,2)):
        count=passes=rows=bits=0
        for b,s,q,obs,k,limit,want in tiny(n,t,n-1,range(n)):
            z=test(b,s,q,obs,k,horizon=1)
            assert z['code']==want
            rows+=z['last_rows'];bits+=z['partners']
            count+=1
            passes+=want
        sizes.append([n,t,count,passes,rows,bits])
        print(sizes[-1],flush=True)
    total=0
    for six in (False,True):
        for info,laws,wires,body,y in plants(six):
            a=test(*laws,body,info['k'],guide=y)
            b=test(*laws,[r[:12] for r in body],info['k'])
            assert a['code']==b['code']==1
            total+=1
    assert total==96
    save('last_controls',dict(tiny=sizes,practice=total,cpu=time.process_time()-st))
def main():
    controls()
    results={}
    primary=load('decision')
    extra={(a,z['m'],z['f']) for a,items in primary.items() for z in items if z['code']==-1}
    budget=600
    for name,laws,wires in packets():
        eye=name=='eye'
        if eye:budget=1800
        for m,model in enumerate(laws):
            for f in (1,3):
                if not eye and (name,m,f) not in extra:continue
                k=6 if eye else 5
                if budget<1:z=dict(code=-2)
                else:
                    z=test(*model,[w[f:] for w in wires],k,seconds=budget-0.5)
                    budget-=z['cpu']
                results.setdefault(name,[]).append(dict(m=m,f=f,k=k,**z))
                save('last',results)
                print(name,m,f,z['code'],z.get('splits'),z.get('partners'),round(budget,2),flush=True)
                if z['code']==1 and eye:return
if __name__=='__main__':main()
