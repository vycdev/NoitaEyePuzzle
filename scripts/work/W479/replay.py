from screen import *
dll=ct.CDLL(str(TMP/'replay.dylib'))
dll.check.argtypes=[ct.c_int,ptr,ptr]
dll.direct.argtypes=[ct.c_int,ct.c_int,ptr,ptr,np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]
dll.direct.restype=None

def direct(z,h):
    r=np.empty((len(h),2))
    dll.direct(len(h),0 if len(z)==1 else 9*136,z,h,r)
    return r

def replay(row):
    d=np.load(TMP/"{}-{}.npz".format(row['arm'],row['i']))
    z,h,u=d['z'],d['h'],d['u']
    assert dll.check(len(z),z,h)==-1
    assert h[0].tolist()==row['h']
    cc=np.array([(z[0,:6]==k).sum() for k in range(K)])
    for ix in np.array_split(sorted(np.where(cc>0)[0],key=cc.__getitem__),4):
        assert np.all(np.sort(u[:,ix])==np.sort(h[0,ix]))
    s=direct(z,h)
    m=direct(z[:1],u)
    p=[(1+sum(v>=a-1e-12 for v in sample))/(1+len(sample))
       for t in (m,s[1:]) for sample,a in zip(t.T,s[0])]
    assert p==row['p']
    return float(max(np.max(abs(s-d['s'])),np.max(abs(m-d['m']))))

if __name__=='__main__':
    start=time.monotonic()
    rows=sum([json.loads((OUT/f'{f}.json').read_text())['rows'] for f in ('eye','controls')],[])
    err=max(map(replay,rows))
    assert err<1e-12
    data=dict(rows=len(rows),max_error=err,seconds=time.monotonic()-start)
    print(data)
    (OUT/'replay.json').write_text(json.dumps(data)+'\n')
