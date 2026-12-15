"""Anonymous decisions. W791's two traversals work with arbitrary gather rows."""
from collections import Counter
import ctypes as ct
from time import process_time as cpu
from setup814 import TMP, W, moves, physical, save, load, eyes, packets

lib=ct.CDLL(str(TMP/'visit.dylib'))
lib.visit.argtypes=[ct.c_int]*7+[ct.c_char_p]*4+[ct.POINTER(ct.c_int)]
lib.visit.restype=ct.c_int

def visit(rows,b,s,q,d,route,limit=37,cap=500000):
    length=len(rows[0])
    assert 1<=length<=12 and all(len(r)==length for r in rows)
    spec=b''.join(r.ljust(12,b'\0') for r in rows)
    count=ct.c_int()
    t=lib.visit(len(b),len(rows),length,d,limit,route,cap,b,s,q,spec,ct.byref(count))
    return ('cap' if t==-2 else 'pass' if t==-1 else 'incompatible',t,count.value)

class Meter:
    def __init__(self,cap=500000,deadline=None):
        self.used=0
        self.cap=cap
        self.deadline=deadline
    def __call__(self):
        if self.used>=self.cap or self.deadline and cpu()>=self.deadline:
            raise W.Cap()
        self.used+=1

def decide(rows,b,s,q,d,switch,route,limit=37,prepared=None,cap=500000,deadline=None):
    pos,tr,ends=moves(s,q,d)
    off=range(1,len(q)+1) # tables 1..n use reader r = index - 1
    split=Meter(cap,deadline)
    try:
        if deadline and cpu()>=deadline: raise W.Cap()
        if route==0:
            nodes,paths=prepared if prepared else W.trie(rows,b,switch)
            tag,t,w=W.positions(nodes,paths,pos,off,limit,switch,split)
        else:
            tag,t,w=W.gather(rows,b,tr,ends,off,limit,switch,split)
        if w is not None:
            physical(rows,b,s,q,d,w,switch,limit)
    except W.Cap:
        tag,t='cap',-2
    return tag,t,split.used

def run(name,models,obs,budget):
    out=[]
    cost=[0.,0.]
    for mi,(b,s,q) in enumerate(models):
        for f in (1,3):
            grid=[]
            for fresh in (False,True):
                rows=[r[f:f+12] if fresh else r[f:] for r in obs]
                start=cpu()
                prep=W.trie(rows,b,fresh)
                cost[0]+=cpu()-start
                grid.append((rows,prep))
            for d in range(1,83):
                row=[mi,f,d]
                for fresh,(rows,prep) in enumerate(grid):
                    z=[]
                    for route in [0,1]:
                        start=cpu()
                        limit=start+budget[route]-cost[route]
                        z.append(visit(rows,b,s,q,d,route) if fresh else
                                 decide(rows,b,s,q,d,False,route,prepared=prep,deadline=limit))
                        cost[route]+=cpu()-start
                    assert z[0][1]==z[1][1] or -2 in (z[0][1],z[1][1]), (name,row,z)
                    row.extend(z)
                if row[3][1]>=0 and row[5][1]>=0:
                    assert row[3][1]<=row[5][1]
                out.append(row)
    summary={}
    for j in [3,5]:
        summary['permanent' if j==3 else 'visit']=dict(
            failure_t=Counter(r[j][1] for r in out),reason=Counter(r[j][0] for r in out),
            splits=[sum(r[k][2] for r in out) for k in (j,j+1)],
            max_split=[max(r[k][2] for r in out) for k in (j,j+1)],
            cap=sum(any(v[1]==-2 for v in r[j:j+2]) for r in out))
    summary['cpu']=cost
    summary['longer_with_fresh']=sum(0<=r[3][1]<12 and (r[5][1]==-1 or r[3][1]<r[5][1]) for r in out)
    assert len(out)==984
    if name=='eye': save('decision_cells',out)
    return summary

if __name__=='__main__':
    assert load('practice')['packets']==48 and load('tiny')['confirmed']
    obs,meta=eyes()
    info={}
    budget=[450.,450.]
    for name,models,rows in packets(obs):
        if name=='eye': budget=[1499.,1499.]
        info[name]=run(name,models,rows,budget)
        print(name,info[name],flush=True)
        for i,x in enumerate(info[name]['cpu']): budget[i]-=x
        assert min(budget)>0
        save('decision',dict(input=meta,packets=info))
