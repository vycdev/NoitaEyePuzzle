"""Re-enumerate with the W595 prefix-rank implementation and price in NumPy."""
from check import *
from audit import residues
from catalog import bulk
import subprocess
import numpy as np
from itertools import chain
B,C,_=load()
def audit():
    certs=json.loads((OUT/'budgets.json').read_text())
    v=np.array([certs[str(q)]['v'] for q in range(3,16)],dtype=np.int64)
    assert np.all(v[:,0]==0) and np.all(v[:,85]>=0)
    for i,q in enumerate(range(3,16)):
        pay=sum(map(int,v[i,1:84]))+27*int(v[i,84])+q*int(v[i,85])
        assert pay==certs[str(q)]['price'] and pay//1000000+1==certs[str(q)]['upper']
    w=np.zeros((84,84),dtype=np.int64)
    for x,y in chain(*C):
        if x!=y:w[x+1,y+1]+=1;w[y+1,x+1]+=1
    buf=np.fromfile(bulk/'pools.bin',dtype='<u8')
    step=50000
    offset=0
    peak=np.full(13,-10**15,dtype=np.int64)
    for t,count in [(1,35291),(2,13688057)]:
        msg=f'5 {t}\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in B)
        raw=np.frombuffer(subprocess.check_output([bulk/'ranks'],input=msg.encode()),dtype='<u8')
        assert len(raw)==count
        assert np.array_equal(raw%(1<<54),buf[offset:offset+count])
        offset+=count+1
        for start in range(0,count,step):
            seq=raw[start:start+step]
            columns=[((seq>>(7*j))&127).astype(np.int32) for j in range(5)]
            score=1000000*sum(w[x,y] for x,y in combinations(columns,2))
            for i in range(13):
                margin=score-sum(v[i,x] for x in columns)-v[i,84]-(t-1)*v[i,85]
                peak[i]=max(peak[i],margin.max())
        print(t,count,peak,flush=True)
    assert np.all(peak<=0)
    save('reprice',dict(peaks=peak.tolist(),counts=[35291,13688057]))
if __name__=='__main__':
    t=time.monotonic()
    audit()
    print(time.monotonic()-t)
