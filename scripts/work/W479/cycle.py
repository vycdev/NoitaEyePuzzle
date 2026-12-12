from audit_cv import check_one
from cv import seeds
from shape import packet
from screen import *
lib=ct.CDLL(str(TMP/'cycle.dylib'))
lib.cycle.argtypes=[ct.c_int,ct.c_int,ptr,np.ctypeslib.ndpointer(np.uint64,flags='C_CONTIGUOUS'),ptr,np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]
lib.cycle.restype=None

def cycle_plant(i):
    g=rng('cycle-plant',i)
    groups=np.array_split(g.permutation(K),4)
    h=np.empty(K,int)
    for k,b in enumerate(groups):h[b]=k
    panels=[]
    for n in lens:
        a=[g.integers(K)]
        while len(a)<n:
            k=(h[a[-1]]+1)%4
            if g.random()>=.65:k=(k+g.integers(1,4))%4
            b=groups[k]
            a.append(g.choice(b[b!=a[-1]]))
        panels.append(np.array(a,'h'))
    return panels

def audit(v,h):
    use=(v>=0)&(h[0,v]>=0)
    live=v[use]
    ok=use[:-1]&use[1:]
    P=sum((h==k).T.astype(float)@(h==(k+1)%4) for k in range(4))/len(h)
    num=P[v[:-1][ok],v[1:][ok]].sum()
    expected=P[np.ix_(live,live)].sum()/(len(live)*(len(live)-1))
    return np.array([num-ok.sum()*expected,ok.sum(),check_one(v,h)[2]])

def trial(x,i,tag):
    a=2 if tag=='cycle' else 1
    if tag=='cycle-eye-R':z=packet(x,rng(tag,i))
    else:
        z=np.full((a+999,9,136),-1,'h')
        for j,v in enumerate(x):z[0,j,:len(v)]=v
        if a==2:z[1]=shuffle(x,rng('cycle-null',i),1)[0]
        z[a:]=shuffle(x,rng(tag+'-N',i),999)
        z[:,~mask]=-1
    raw=np.empty((len(z),9,3))
    saved=np.empty((a,9,96,K),'h')
    lib.cycle(len(z),a,z,seeds,saved,raw)
    err=max(max(abs(audit(z[k,j],saved[k,j])-raw[k,j])) for k in range(a) for j in range(9))
    assert err<1e-10
    s=np.stack([raw[:,:,0].sum(1)/raw[:,:,1].sum(1),raw[:,:,2].mean(1)],axis=1)
    assert np.isfinite(s).all()
    p=(1+(s[None,a:]>=s[:a,None]-1e-12).sum(1))/1000
    return dict(i=i,tag=tag,s=s[:a].tolist(),p=p.tolist(),q=np.quantile(s[a:],[.025,.5,.975],axis=0).tolist(),err=err)

def report(rows):
    for tag,k in [('cycle',0),('cycle',1),('cv',0)]:
        sel=[r for r in rows if r['tag']==tag]
        s=np.array([r['s'][k] for r in sel])
        p=np.array([r['p'][k] for r in sel])
        ok=(p<=.025)&(s>0)
        print(tag,k,ok.sum(0),ok.all(1).sum(),np.median(s,axis=0))
    print(max(r['err'] for r in rows),[r for r in rows if r['tag'].startswith('cycle-eye')])

if __name__=='__main__':
    part=int(sys.argv[1])
    if part==2:
        report(sum([json.loads((OUT/f'cycle{i}.json').read_text())['rows'] for i in [0,1]],[]))
    else:
        start=time.monotonic()
        rows=[]
        for i in range(part,24,2):
            rows.append(trial(cycle_plant(i),i,'cycle'))
            rows.append(trial(plant(i,arm='cv-plant')[0],i,'cv'))
            print(i,time.monotonic()-start,flush=True)
        rows.append(trial(eye(),0,['cycle-eye','cycle-eye-R'][part]))
        (OUT/f'cycle{part}.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows))+'\n')
