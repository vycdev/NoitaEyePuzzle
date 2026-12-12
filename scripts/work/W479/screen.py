from pathlib import Path
import csv, ctypes as ct, hashlib, json, sys, time
import numpy as np
sys.path.insert(0,'scripts')
import corpus

OUT=Path('results/work/W479')
TMP=Path('generated/work_W479')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
A=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
lens=np.array([98,102,117,101,136,123,118,119,113])
mask=np.arange(max(lens))[None,:]<lens[:,None]
mask[:,:24]=False
assert len(A)==18
for row in A:
    for name,(u,v) in zip(row['bodies'],row['coordinates']):
        mask[names.index(name),u:v]=False
K=83
dll=ct.CDLL(str(TMP/'link.dylib'))
ptr=np.ctypeslib.ndpointer(np.int16,flags='C_CONTIGUOUS')
dll.link4.argtypes=[ct.c_int,ct.c_int,ptr,ptr]
dll.link4.restype=None

def eye():
    data=corpus.load()
    with open('data/derived/trigrams.csv') as f: rows=list(csv.DictReader(f))
    panels=[]
    for name in corpus.NAMES:
        entry=data[name]
        tri=corpus.triangles(entry['rows'])
        assert tri==entry['trigrams']
        csvrows=[r for r in rows if r['message']==name]
        assert len(tri)==len(csvrows)
        for t,r in zip(tri,csvrows):
            assert [str(t[k]) for k in ('index','row_pair','type','value')]==[r[k] for k in ('index','row_pair','type','value')]
            assert ''.join(map(str,t['digits']))==r['digits_base5']
        assert [t['value'] for t in tri]==entry['values']
        panels.append(entry['values'][1:])
    assert list(map(len,panels))==list(lens) and all(p[0]==66 for p in panels)
    chart=np.unique(sum(panels,[]))
    assert len(chart)==K
    for row in A:
        a,b=[panels[names.index(n)][s:e] for n,(s,e) in zip(row['bodies'],row['coordinates'])]
        assert list(map(dict(row['forward_map']).__getitem__,a))==b
    return [np.searchsorted(chart,p).astype('h') for p in panels]

def rng(arm,i):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(f'W479|{arm}|{i}'.encode()).digest(),'big'))

def plant(i,p=.65,arm='plant'):
    g=rng(arm,i)
    groups=np.array_split(g.permutation(K),4)
    h=np.empty(K,int)
    for k,b in enumerate(groups):h[b]=k
    panels=[]
    for n in lens:
        a=[g.integers(K)]
        while len(a)<n:
            k=h[a[-1]]
            if g.random()>=p:k=(k+g.integers(1,4))%4
            b=groups[k]
            a.append(g.choice(b[b!=a[-1]]))
        panels.append(np.array(a,'h'))
    return panels,h

def shuffle(panels,g,num,protected=False):
    packet=np.full((num,9,max(lens)),-1,'h')
    for j,x in enumerate(panels):
        n=len(x)
        assert np.all(x[:-1]!=x[1:])
        pick=np.where(mask[j,:n])[0] if protected else np.arange(24,n)
        v=np.tile(x,(num,1))
        todo=np.arange(num)
        while len(todo):
            v[todo[:,None],pick]=g.permuted(v[todo[:,None],pick],axis=1)
            todo=todo[np.any(v[todo,1:]==v[todo,:-1],axis=1)]
        assert np.all(np.sort(v,axis=1)==np.sort(x))
        packet[:,j,:n]=v
    return packet

def train(z):
    x=np.ascontiguousarray(z[:,:6].reshape(len(z),-1))
    out=np.empty((len(x),K),'h')
    dll.link4(len(x),x.shape[1],x,out)
    return out

def counts(y):
    return np.stack([np.bincount(v[v>=0],minlength=K) for v in y])

def score(y,h):
    # y is a batch of three-panel test sets or one shared set
    n=len(h)
    valid=h>=0
    sizes=np.sort(counts(h))[:,-4:]
    ids=np.argsort(np.where(valid,h,K),axis=1,kind='stable')
    hg=np.take_along_axis(h,ids,axis=1)
    groups=np.cumsum(np.diff(hg,axis=1,prepend=-2)!=0,axis=1)-1
    group=np.empty_like(h)
    np.put_along_axis(group,ids,groups,axis=1)
    group[~valid]=-1
    adj=edges=exp=0
    within=total=0
    for v in y.transpose(1,0,2):
        a=np.column_stack([group,np.full(n,-1)])[np.arange(n)[:,None],v]
        pair=(a[:,1:]>=0)&(a[:,:-1]>=0)
        e=pair.sum(1)
        adj=adj+((a[:,1:]==a[:,:-1])&pair).sum(1)
        edges=edges+e
        m=(a[:,:,None]==np.arange(4)).sum(1)
        nn=m.sum(1)
        exp=exp+e*(m*(m-1)).sum(1)/np.maximum(1,nn*(nn-1))
        c=counts(v)
        # |x-y| counts thresholds separating x and y.
        for t in range(1,c.max()+1):
            large=(c>=t)&valid
            b=large.sum(1)
            total=total+b*(valid.sum(1)-b)
            for k in range(4):
                sel=group==k
                b=(large&sel).sum(1)
                within=within+b*(sel.sum(1)-b)
    nw=(sizes*(sizes-1)).sum(1)//2
    nb=valid.sum(1)*(valid.sum(1)-1)//2-nw
    return np.stack([(adj-exp)/edges,((total-within)/nb-within/nw)/3],axis=1),sizes

def membership(x,h,g):
    c=counts(x[None,:])[0]
    order=np.lexsort((np.arange(K),c))
    u=np.tile(h,(1999,1))
    for ix in np.array_split(order[c[order]>0],4):
        u[:,ix]=g.permuted(u[:,ix],axis=1)
    return u

def test(obs,m,n):
    assert np.isfinite(np.vstack([obs,m,n])).all()
    p=np.concatenate([((v>=obs-1e-12).sum(0)+1)/(len(v)+1) for v in (m,n)])
    ix=p.argsort()
    holm=np.empty(4)
    holm[ix]=np.minimum(1,np.maximum.accumulate(p[ix]*np.arange(4,0,-1)))
    return p.tolist(),holm.tolist()

def run(panels,arm,i,truth=None,protected=False,learn=train):
    z=shuffle(panels,rng(arm+'-N',i),999,protected)
    base=np.full((1,9,max(lens)),-1,'h')
    for j,x in enumerate(panels):base[0,j,:len(x)]=x
    z=np.concatenate((base,z))
    z[:,~mask]=-1
    h=learn(z)
    u=membership(z[0,:6].ravel(),h[0],rng(arm+'-M',i))
    s,sizes=score(z[:,6:],h)
    m,_=score(z[:1,6:],u)
    p,q=test(s[0],m,s[1:])
    ok=sizes[0,0]>=5 and min(s[0])>0 and max(q)<=.05
    np.savez(TMP/f'{arm}-{i}',z=z,h=h,u=u,s=s,m=m,truth=truth if truth is not None else [])
    return dict(arm=arm,i=i,s=s[0].tolist(),sizes=sizes[0].tolist(),p=p,holm=q,hit=bool(ok),
                validN=int((sizes[1:,0]>=5).sum()),h=h[0].tolist(),
                quantiles=[np.quantile(v,[.025,.5,.975],axis=0).tolist() for v in (m,s[1:])])

def controls():
    for i in range(24):
        a,h=plant(i)
        b=shuffle(a,rng('independent',i),1)[0]
        yield a,'positive',i,h
        yield [v[:n] for n,v in zip(lens,b)],'negative',i,h

def execute(cases,file,**kw):
    start=time.monotonic()
    rows=[]
    for case in cases:
        row=run(*case,**kw)
        rows.append(row)
        print(row['arm'],row['i'],row['sizes'],row['s'],row['p'],row['hit'],flush=True)
    data=dict(seconds=time.monotonic()-start,rows=rows)
    (OUT/file).write_text(json.dumps(data,separators=(',',':'))+'\n')
    print(data['seconds'])

if __name__=='__main__':
    if sys.argv[1]=='controls':execute(controls(),'controls.json')
    if sys.argv[1]=='eye':execute([(eye(),'eye',0)],'eye.json')
