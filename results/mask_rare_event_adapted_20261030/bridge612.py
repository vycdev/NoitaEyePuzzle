"""Authentication, binary packets and serial compiled-engine entry points."""
import struct,subprocess
from engine612 import *
def packet(path,book,k,opening,other=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('wb') as f:
        def ints(*v):f.write(struct.pack('<'+'i'*len(v),*v))
        ints(612,book.A)
        for cf in book.cdfs:
            counts=np.diff(cf.astype(np.int64),axis=1,prepend=np.zeros((len(cf),1),dtype=np.int64))
            probs=counts/counts.sum(1,keepdims=True)
            f.write(probs.astype('<f8').tobytes())
        for key in (k,other or k):
            ints(len(key['deck']),len(key['read']),{'K0':0,'LF4':1,'QT':2}[key['kind']],key['d'],int(key['guard']),key['spare'])
            for field in ('deck','S','read','actions'):f.write(np.asarray(key[field],dtype=np.uint8).tobytes())
        ints(len(opening),*map(int,opening))
    return path

def compiled(path,mode,source,target,horizon,effort,seed_or_secs,rate=1/12,mutation=False):
    cmd=[str(G/'adapted612'),str(path),mode,str({'S1':1,'S2':2,'K0single':3}.get(source,source)),str({'T1':1,'T2':2,'T3':3,'PREFIX':4,'NE':5,'ANY13':6}.get(target,target)),str(horizon),str(effort),str(seed_or_secs),str(rate)]
    if mode!='census':cmd.append(str(int(mutation)))
    p=subprocess.run(cmd,capture_output=True,text=True,check=True)
    return json.loads(p.stdout)

def fast_smc(k,book,opening,source,target,particles,seed,rate=1/12,independent_key=None,horizon=None,mutation=False,path=None,**kw):
    if kw:raise ValueError(kw)
    path=packet(path or G/'tmp'/'current.packet',book,k,opening,independent_key)
    horizon=horizon or (25 if target=='T1' else 65 if source=='K0single' else 33)
    return dict(seed=seed,**compiled(path,'smc',source,target,horizon,particles,seed,rate,mutation))

def audit():
    bs=books();save(P/'BOOK_AUDIT.json',[dict(**b.meta,normalized_letters=len(b.text),A=b.A) for b in bs]);return bs
