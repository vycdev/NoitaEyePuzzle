"""Exact A4 shared-output tree search on published geometry, never Eye values."""
from fs1020_common import *
from tol1001_physical import physical_key
GROUPS=[(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
class Geometry:
    def __init__(self,A,w,cap=60):
        self.A=A;self.w=w;self.r,self.h,self.m=physical_key('M61_A4',w,list(range(83)),A)
        self.ri={p:a for a,p in enumerate(self.r)};self.nodes=0;self.start=time.monotonic();self.cap=cap;self.deepest=0
    def options(self,decks,previous):
        return [p for p in range(83)if p!=previous and all(row[p] in self.ri for row in decks)]
    def step(self,decks,p):
        return [[self.m[self.ri[row[p]]][v] for v in row]for row in decks]
    def tick(self,depth):
        self.nodes+=1;self.deepest=max(self.deepest,depth)
        if time.monotonic()-self.start>self.cap:raise TimeoutError()
    def block(self,bs,decks,t,previous,target,finish):
        self.tick(t)
        if t==target:return finish(decks,previous)
        for p in self.options(decks,previous):
            z=self.block(bs,self.step(decks,p),t+1,p,target,finish)
            if z is not None:
                for b in bs:z[b].insert(0,p)
                return z
        return None
    def leaves(self,bs,decks,previous):
        # Choose pairwise distinct fork outputs. Once forked every leaf is free.
        domains=[[p for p in range(83)if p!=previous and row[p]in self.ri]for row in decks]
        def rec(i,used,out):
            if i==len(bs):return {b:[p] for b,p in zip(bs,out)}
            for p in domains[i]:
                if p not in used:
                    z=rec(i+1,used|{p},out+[p])
                    if z:return z
            return None
        return rec(0,set(),[])
    def fork(self,parts,decks,bs,t,previous):
        # Enumerate the first symbol of each child jointly to preserve all exact forks.
        candidates=[]
        for child,fn in parts:
            ds=[decks[bs.index(b)]for b in child]
            candidates.append((child,fn,ds,self.options(ds,previous)))
        def rec(j,used,rows):
            if j==len(candidates):return rows
            child,fn,ds,opts=candidates[j]
            for p in opts:
                if p in used:continue
                if len(child)==1:z={child[0]:[]}
                else:z=fn(self.step(ds,p),t+1,p)
                if z is None:continue
                z={b:[p]+v for b,v in z.items()}
                zz=rec(j+1,used|{p},{**rows,**z})
                if zz is not None:return zz
            return None
        return rec(0,set(),{})
    def triple0(self,d,t,p):return self.block([0,1,2],d,t,p,24,lambda dd,pp:self.leaves([0,1,2],dd,pp))
    def triple6(self,d,t,p):return self.block([6,7,8],d,t,p,20,lambda dd,pp:self.leaves([6,7,8],dd,pp))
    def four(self,d,t,p):return self.block([4,6,7,8],d,t,p,9,lambda dd,pp:self.fork([([4],None),([6,7,8],self.triple6)],dd,[4,6,7,8],9,pp))
    def six(self,d,t,p):return self.block([3,4,5,6,7,8],d,t,p,5,lambda dd,pp:self.fork([([3],None),([5],None),([4,6,7,8],self.four)],dd,[3,4,5,6,7,8],5,pp))
    def solve(self,decks):
        return self.block(list(range(9)),decks,0,-1,2,lambda dd,pp:self.fork([([3,4,5,6,7,8],self.six),([0,1,2],self.triple0)],dd,list(range(9)),2,pp))

def key_probe():
    checkpoint('stage1_key_geometry_before')
    rows=[]
    for A in [27,30]:
        total=0;witness=None;status='UNSAT'
        for x in range(A):
            for k in range(A):
                g=Geometry(A,[x,k,0,0],cap=30)
                try:result=g.solve([g.m[s%A]for s in C0])
                except TimeoutError:status='UNKNOWN';result=None
                total+=g.nodes
                if result is not None:
                    witness=dict(w=[x,k,0,0],sites=[result[b]for b in range(9)]);status='SAT';break
                if status=='UNKNOWN':break
            if status!='UNSAT':break
        rows.append(dict(A=A,status=status,nodes=total,witness=witness));print(A,status,total,flush=True)
    write(G/'key_geometry.json',rows)
    checkpoint('stage1_key_geometry_checkpoint',rows=[dict(A=r['A'],status=r['status'],nodes=r['nodes'])for r in rows])
if __name__=='__main__':key_probe()
