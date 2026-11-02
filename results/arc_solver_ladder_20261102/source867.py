"""787's exact SB3L equality/Gibbs recipe, with an explicit A27 FI adapter."""
from common867 import *
import ctypes as C
import numpy as np
BOOKFILE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
PLAN=read(G/'source_plan.json')
MODELS={}
def topology():
    ids=PLAN['ids'];pairs=[]
    for i in range(9):
        for j in range(i+1,9):
            f=next(t for t in range(min(L[i],L[j])) if ids[OFF[i]+t]!=ids[OFF[j]+t])
            pairs.append([i,j,f])
    return pairs
def loadmodel(index,A=27):
    books=read(BOOKFILE);lang='en' if index%2==0 else 'fi'
    book=[b for b in books if b['language']==lang][(index//2)%(3 if lang=='en' else 6)]
    k=(book['book'],A)
    if k in MODELS:return MODELS[k]
    # A27 is explicitly requested. FI's historical A30 becomes ASCII A27.
    text=book['text'].lower().translate(str.maketrans({'ä':'a','ö':'o','å':'a'}))
    alphabet='abcdefghijklmnopqrstuvwxyz '
    base=np.fromiter((alphabet.index(c) for c in text),dtype=np.int32)
    seq=(base if A==27 else base%A).astype(np.int32)
    cts=[]
    for n in range(1,5):
        code=np.zeros(len(seq)-n+1,dtype=np.int64)
        for j in range(n):code=code*A+seq[j:j+len(code)]
        cts.append(np.bincount(code,minlength=A**n).reshape((A,)*n))
    p=(cts[0]+.1)/(len(seq)+.1*A)
    for n in range(2,5):p=(cts[n-1]+10*np.expand_dims(p,0))/(cts[n-1].sum(axis=-1,keepdims=True)+10)
    m=dict(A=A,book=book['book'],language=lang,logp=np.ascontiguousarray(np.log(p).ravel()),
           alphabet=alphabet if A==27 else alphabet[:A],corpus_hash=digest(text),
           source_alphabet=book['alphabet'],adapter='FI ä/å→a ö→o; smaller-size alphabet quotient modulo A')
    MODELS[k]=m;return m
def draw(trial,index,A=27):
    m=loadmodel(index,A);p=PLAN
    lib=C.CDLL(str(G/'source_sampler867.dylib'))
    lib.sample759.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
    ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32)
    cl=np.array(p['clauses'],np.int32);offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
    vals=np.empty(len(p['groups']),np.int32)
    seed=int.from_bytes(hashlib.sha256(canonical([759000000,'source',trial,0]).encode()).digest()[:8],'little')
    for attempt in range(100):
        rc=lib.sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),m['logp'].ctypes.data,seed+attempt,vals.ctypes.data)
        if rc:raise RuntimeError(('source sampler',rc))
        flat=vals[ids].tolist();pt=[flat[o:o+n] for o,n in zip(OFF,L)]
        # Same global no24 acceptance as787, before key construction.
        bad=any(pt[i][s:s+24]==pt[j][s:s+24] for i,j,f in topology() for s in range(f+1,min(L[i],L[j])-23))
        if not bad:break
    else:raise RuntimeError('source no24 retries')
    assert all(len({flat[x] for x in group})==1 for group in p['groups'])
    assert all(vals[x]!=vals[y] for x,y in p['neq'])
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in topology())
    return dict(trial=trial,index=index,A=A,book=m['book'],language=m['language'],pt=pt,
                source_hash=digest(pt),seed=seed+attempt,source_attempts=attempt+1,alphabet=m['alphabet'])
