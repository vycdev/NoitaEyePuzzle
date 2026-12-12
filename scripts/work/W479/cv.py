from screen import *
dll=ct.CDLL(str(TMP/'cv.dylib'))
dll.folds.argtypes=[ct.c_int,ct.c_int,ptr,ptr,np.ctypeslib.ndpointer(np.uint64,flags='C_CONTIGUOUS'),ptr,np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]
dll.folds.restype=None
seeds=np.array([int.from_bytes(hashlib.sha256(f'W479|schedule|{i}'.encode()).digest()[-8:],'big') for i in range(9)],np.uint64)

def compute(z,t,audit):
    saved=np.empty((audit,9,96,K),'h')
    out=np.zeros((len(z),9,2,3))
    dll.folds(len(z),audit,z,t,seeds,saved,out)
    return saved,out

def pools(out):
    return np.stack([out[:,:,:,0].sum(1)/np.maximum(out[:,:,:,1].sum(1),1),out[:,:,:,2].mean(1)],axis=-1)

def packet(panels,h,i,kind,num=999):
    a=1 if kind!='cv' else 2
    z=np.full((a+num,9,136),-1,'h')
    for j,x in enumerate(panels):z[0,j,:len(x)]=x
    if a==2:z[1]=shuffle(panels,rng('cv-null',i),1)[0]
    z[a:]=shuffle(panels,rng(kind+'-N',i),num,kind=='cv-fixed')
    z[:,~mask]=-1
    saved,out=compute(z,h.astype('h'),a)
    scores=pools(out)
    np.savez(TMP/f'{kind}-{i}',z=z[:a],truth=h,out=out,saved=saved)
    p=((scores[None,a:]>=scores[:a,None]-1e-12).sum(axis=1)+1)/(num+1)
    return dict(kind=kind,i=i,s=scores[:a].tolist(),p=p.tolist(),quantiles=np.quantile(scores[a:],[.025,.5,.975],axis=0).tolist())

if __name__=='__main__':
    part=int(sys.argv[1])
    start=time.monotonic()
    rows=[]
    for i in range(part,24,2):
        x,h=plant(i,arm='cv-plant')
        r=packet(x,h,i,'cv')
        rows.append(r)
        print(i,time.monotonic()-start,r['p'],flush=True)
    tag=['cv-eye','cv-fixed'][part]
    rows.append(packet(eye(),np.full(K,-1),0,tag))
    (OUT/f'cv{part}.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows))+'\n')
