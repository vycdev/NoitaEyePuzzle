from audit_cv import check_one
from cv import compute,pools
from screen import eye,plant,K,lens,names,rng,TMP,OUT,mask
import numpy as np
import sys,time,json

def generate(i,k):
    if k==4:return plant(i,arm='shape-4')[0]
    g=rng(f'shape-{k}',i)
    groups=np.array_split(g.permutation(K),k)
    p=1/k+(1-1/k)*8/15
    a=np.empty(K,int)
    for j,u in enumerate(groups):a[u]=j
    panels=[]
    for n in lens:
        x=[g.integers(K)]
        while len(x)<n:
            j=a[x[-1]]
            if g.random()>=p:j=(j+g.integers(1,k))%k
            u=groups[j]
            x.append(g.choice(u[u!=x[-1]]))
        panels.append(np.array(x,'h'))
    return panels

def packet(panels,g):
    z=np.full((1000,9,max(lens)),-1,'h')
    for j,x in enumerate(panels):
        n=len(x)
        pick=np.where(mask[j,:n])[0]
        c=np.bincount(x[pick],minlength=K)
        groups=[np.where(c==v)[0] for v in np.unique(c) if v>0]
        order=np.tile(np.arange(K),(1000,1))
        v=np.tile(x,(1000,1))
        todo=np.arange(1,1000)
        while len(todo):
            for ix in groups:
                order[todo[:,None],ix]=g.permuted(order[todo[:,None],ix],axis=1)
            v[todo[:,None],pick]=order[todo[:,None],x[pick]]
            todo=todo[np.any(v[todo,1:]==v[todo,:-1],axis=1)]
        assert np.all(np.sort(v,axis=1)==np.sort(x))
        inv=np.argsort(order,axis=1)
        assert np.all(np.take_along_axis(inv,v[:,pick],axis=1)==x[pick])
        assert np.all(v[:,1:]!=v[:,:-1])
        z[:,j,pick]=v[:,pick]
    return z

def run(x,i,tag):
    z=packet(x,rng(f'shape-{tag}-R',i))
    h,out=compute(z,np.full(K,-1,'h'),1)
    s=pools(out)[:,0]
    p=((s[1:]>=s[0]-1e-12).sum(0)+1)/1000
    err=max(np.max(abs(np.array(check_one(z[0,j],h[0,j]))-out[0,j,0])) for j in range(9))
    assert err<1e-10
    return dict(tag=tag,i=i,s=s[0].tolist(),p=p.tolist(),q=np.quantile(s[1:],[.025,.5,.975],axis=0).tolist(),error=err)

def report(rows):
    for k in ['4','local','2','8']:
        sel=[r for r in rows if r['tag']==k]
        s=np.array([r['s'] for r in sel])
        p=np.array([r['p'] for r in sel])
        calls=(s>0)&(p<=.025)
        print(k,len(sel),calls.sum(0),calls.all(1).sum(),np.median(s,axis=0))
    print(max(r['error'] for r in rows),[r for r in rows if r['tag']=='eye'])

if __name__=='__main__':
    part=int(sys.argv[1])
    if part==2:
        report(sum([json.loads((OUT/f'shape{i}.json').read_text())['rows'] for i in [0,1]],[]))
    else:
        start=time.monotonic()
        rows=[]
        for i in range(part,24,2):
            for k in [4,2,8]:
                x=generate(i,k)
                rows.append(run(x,i,str(k)))
                if k==4:
                    g=rng('shape-local',i)
                    local=[g.permutation(K)[v].astype('h') for v in x]
                    rows.append(run(local,i,'local'))
            print(i,time.monotonic()-start,flush=True)
        if part==0:rows.append(run(eye(),0,'eye'))
        (OUT/f'shape{part}.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows))+'\n')
