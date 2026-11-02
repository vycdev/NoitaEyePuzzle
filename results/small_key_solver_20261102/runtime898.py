"""Task-only controller utilities; imports never open Eye/truth inputs."""
import os,sys,time,ctypes as C,json,hashlib,random
from pathlib import Path
sys.dont_write_bytecode=True
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[name]='1'
from independent898 import *
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import numpy as np
G=ROOT/'generated';OFF=[sum(LENGTHS[:b]) for b in range(9)]
LIB=C.CDLL(str(G/'search_capped898.dylib'));P=C.c_void_p
LIB.init898.argtypes=[C.c_int]
LIB.labels898.argtypes=[P,P,P,P];LIB.labels898.restype=C.c_int
LIB.search898.argtypes=[P,P,P,P,C.c_int,P,C.c_double,P,P,P,P,P];LIB.search898.restype=C.c_int
LIB.eval898.argtypes=[P,P,P,C.c_int,C.c_int,P,C.c_double,P,P,P];LIB.eval898.restype=C.c_int
LIB.limitsearch898.argtypes=[C.c_double]
CURRENT=None
def init(A):
    global CURRENT
    if CURRENT!=A:LIB.init898(A);CURRENT=A
def arr(x,dtype=np.int32):return np.ascontiguousarray(x,dtype=dtype)
def ptr(x):return None if x is None else x.ctypes.data
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(name):return json.loads((ROOT/name).read_text())
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,LENGTHS)]
def labels(cipher,A,known=None):
    init(A);c=arr(sum(cipher,[]));k=None if known is None else arr(sum(known,[]));out=np.empty(720*6806*3,np.int32);stats=np.zeros(3,np.uint64);t=time.monotonic()
    n=LIB.labels898(ptr(c),ptr(k),ptr(out),ptr(stats))
    return out[:3*n].reshape(-1,3).copy(),{'seconds':time.monotonic()-t,'affine_route_checks':int(stats[0]),'bank_probes':int(stats[1]),'unique_warmup_tests':int(stats[2]),'label_candidates':n}
def search(cipher,A,fixed,lp=None,bound=-1e290,known=None,labelset=None,cap=1e90):
    init(A);c=arr(sum(cipher,[]));k=None if known is None else arr(sum(known,[]));f=arr(fixed)
    ls,lsrow=labels(cipher,A,known) if labelset is None else (arr(labelset),{})
    bestkey=np.full(8,-1,np.int32);plain=np.full(1027,-1,np.int32);score=C.c_double();stats=np.zeros(4,np.uint64);mc=C.c_int();t=time.monotonic();LIB.limitsearch898(cap)
    n=LIB.search898(ptr(c),ptr(k),ptr(f),ptr(ls),len(ls),ptr(lp),bound,ptr(bestkey),ptr(plain),C.byref(score),ptr(stats),C.byref(mc))
    elapsed=time.monotonic()-t
    return {'found':n,'best_key':{'A':A,'w':bestkey[:6].tolist(),'mul':int(bestkey[6]),'off':int(bestkey[7])} if n else None,'plaintext':split(plain.tolist()) if n else None,'score':score.value if n else None,'seconds':elapsed,'label_filter':lsrow,'tested_words':int(stats[0]),'legal_above_bound':int(stats[1]),'failed_words':int(stats[2]),'capped':bool(stats[3]),'known_characters_sufficient_upper_bound':max(36,mc.value) if known is not None else None,'labelset':ls.tolist()}
def evaluate(cipher,k,lp=None,bound=-1e290,known=None):
    init(k['A']);c=arr(sum(cipher,[]));w=arr(k['w']);kn=None if known is None else arr(sum(known,[]));plain=np.full(1027,-1,np.int32);score=C.c_double();matched=C.c_int()
    ok=LIB.eval898(ptr(c),ptr(kn),ptr(w),k['mul'],k['off'],ptr(lp),bound,ptr(plain),C.byref(score),C.byref(matched))
    return {'legal':bool(ok),'score':score.value if ok else None,'prefix_score':score.value,'matched':matched.value,'plaintext':split(plain.tolist()) if ok else None}
def lm_score(pt,lp,A):
    total=0.
    for body in pt:
        for i in range(3,len(body)):
            code=0
            for a in body[i-3:i+1]:code=code*A+a
            total+=float(lp[code])
    return total
def machine(stage,seconds,**kw):
    path=ROOT/'MACHINE.jsonl'
    used=sum(json.loads(x)['seconds'] for x in path.read_text().splitlines()) if path.exists() else 0.
    assert used+seconds<=3600,'SIXTY_MINUTE_MACHINE_CAP'
    with path.open('a') as f:f.write(json.dumps({'stage':stage,'seconds':seconds,'total_seconds':used+seconds,**kw})+'\n')
    return used+seconds
def sources():return read('generated/SOURCES.json')
def passage(A,rng,lo=.0,hi=.2):
    b=next(b for b in sources() if b['role']=='plant' and b['A']==A);seq=np.load(G/b['sequence_file']);start=rng.randrange(int(lo*len(seq)),int(hi*len(seq))-1027)
    return split(seq[start:start+1027].tolist()),{'book':b['book'],'offset':start,'interval':[lo,hi]}
def model(A):return np.load(G/f'lm{A}.npy')
def drawplant(A,seed,lo=0.,hi=.2):
    rng=random.Random(seed);pt,src=passage(A,rng,lo,hi);k=key(rng,A);c=encode(pt,**k)
    return {'seed':seed,'source':src,'key':k,'plaintext':pt,'ciphertext':c,'ciphertext_hash':digest(c),'plaintext_hash':digest(pt)}
