"""Synthetic CT geometry witness, with free names and no Eye packet input."""
from fs1020_common import *
from fs1020_geometry import Geometry
import numpy as np

def find(A,cap=90):
    began=time.monotonic();nodes=0;tests=0
    for x in range(A):
        g=Geometry(A,[x,0,0,0],cap=cap);m=np.array(g.m,dtype=np.int32);ri=np.full(83,-1);ri[g.r]=np.arange(A)
        def search(d,aa,path,pool=None,after2=None):
            nonlocal nodes,tests
            nodes+=1
            if time.monotonic()-began>cap:raise TimeoutError()
            if len(path)==5:
                for sixids in itertools.combinations(aa.tolist(),6):
                    leftovers=[a for a in pool if a not in sixids]
                    if len(leftovers)<3:continue
                    d5={int(a):d[i].tolist() for i,a in enumerate(aa)}
                    for triple6 in itertools.combinations(sixids,3):
                        for four in [a for a in sixids if a not in triple6]:
                            singles=[a for a in sixids if a not in triple6 and a!=four]
                            chosen=[singles[0],four,singles[1],*triple6]
                            ds=[d5[a]for a in chosen];tests+=1
                            z=g.fork([([3],None),([5],None),([4,6,7,8],g.four)],ds,[3,4,5,6,7,8],5,path[-1])
                            if z is None:continue
                            for triple0 in itertools.combinations(leftovers,3):
                                dz=[after2[a]for a in triple0]
                                for p in g.options(dz,path[1]):
                                    if p==path[2]:continue
                                    zz=g.triple0(g.step(dz,p),3,p)
                                    if zz is None:continue
                                    for b in [0,1,2]:zz[b]=path[:2]+[p]+zz[b]
                                    for b in [3,4,5,6,7,8]:z[b]=path[:5]+z[b]
                                    first=[*triple0,*chosen]
                                    return dict(A=A,w=[x,0,0,0],leading=first,sites=[(zz|z)[b]for b in range(9)],nodes=nodes,tests=tests)
                return None
            needed=9 if len(path)<2 else 6
            legal=ri[d]>=0
            if not path:legal &= np.array(g.r)[aa,None]!=np.arange(83)[None,:]
            for p in np.flatnonzero(legal.sum(axis=0)>=needed):
                p=int(p)
                if path and p==path[-1]:continue
                idx=np.flatnonzero(legal[:,p]);dd=d[idx];bb=ri[dd[:,p]];nxt=m[bb[:,None],dd];ats=aa[idx]
                newpool=pool;newafter=after2
                if len(path)==1:newpool=ats.tolist();newafter={int(a):nxt[i].tolist()for i,a in enumerate(ats)}
                got=search(nxt,ats,path+[p],newpool,newafter)
                if got:return got
            return None
        got=search(m,np.arange(A),[])
        if got:return got
    return None

def main():
    checkpoint('stage1_CT_witness_before')
    rows=[]
    for A in [27,30]:
        try:w=find(A);status='SAT'if w else'UNSAT'
        except TimeoutError:w=None;status='UNKNOWN'
        rows.append(dict(A=A,status=status,witness=w));print(A,status,flush=True)
    write(G/'ct_geometry.json',rows)
    checkpoint('stage1_CT_witness_checkpoint',status=[r['status']for r in rows])
if __name__=='__main__':main()
