"""Look for attaining witnesses. All scores recomputed by direct projection."""
from budget import *
from scipy.optimize import milp,LinearConstraint,Bounds
import subprocess
certs=json.loads((OUT/'budgets.json').read_text())
def witness(q,ids):
    data=columns(ids)
    cover=[sorted(int(x)-1 for x in r[:5] if x) for r in data]
    assert len(cover)==27 and sorted(chain(*cover))==list(range(83))
    d=[];cuts=[]
    for i,r in enumerate(cover):
        t=1 if all(phases(w,r,1) for w in B) else 2
        if t==2:d.append(i)
        cuts.append([pads(w,r,True,t)[0] for w in B])
    score=515-sum(map(len,mismatches(cover,C)))
    assert score==1+int(data[:,6].sum())<=certs[str(q)]['upper'] and len(d)<=q
    return dict(cover=cover,cuts=cuts,double=d,score=score)

def run(q,extra,seconds):
    c=certs[str(q)]
    g=np.empty(n,dtype='int64')
    assert price(c['v'],g)[0]<=0
    lim=c['price']%scale+scale*extra
    ix=np.flatnonzero(g<=lim)
    if len(ix)>4500:
        ix=ix[np.argpartition(g[ix],4499)[:4500]]
    ix=np.unique(np.r_[ix,c['support']])
    data=columns(ix)
    a=mat(data)
    rhs=np.r_[np.ones(83),27,q]
    res=milp(-data[:,6].astype(float),integrality=1,bounds=Bounds(0,1),
             constraints=LinearConstraint(a,rhs,rhs),
             options={'threads':1,'time_limit':seconds,'mip_rel_gap':0})
    print(q,extra,len(ix),res.status,res.fun,flush=True)
    if res.x is None:return
    r=witness(q,ix[res.x>.5])
    path=OUT/'proposals.json'
    out=json.loads(path.read_text()) if path.exists() else {}
    if str(q) not in out or r['score']>out[str(q)]['score']:
        out[str(q)]=dict(extra=extra,**r)
        save('proposals',out)

if __name__=='__main__':
    if len(sys.argv)>1:run(*map(int,sys.argv[1:]))
    else:
        t=time.monotonic()
        for q in range(4,15):
            for extra in ([2,4,8] if q==4 else [1,3]):
                try:subprocess.run([sys.executable,'-Bu',__file__,str(q),str(extra),'12'],timeout=25,check=True)
                except subprocess.TimeoutExpired:print('timeout',q,extra,flush=True)
                path=OUT/'proposals.json'
                if path.exists() and json.loads(path.read_text()).get(str(q),{}).get('score',0)==certs[str(q)]['upper']:break
        print(time.monotonic()-t)
