"""F3 (added after the frozen 16-cell result, labelled as such): arbitrary interleaving with pauses.
Pairwise necessary condition = monotone path in the 2-D grid of request counts; nine-panel DFS with a node cap."""
import sys, json, time, random
sys.path.insert(0,'C:/Users/Vycto/eyeopus/W730')
from w730lib import *

def hold(C0,P,m,a,retain):
    if a==0: return C0[m]
    if a==len(P[m]) and not retain: return None
    return P[m][a-1]

def pair_path(C0,P,i,j,retain):
    Li,Lj=len(P[i]),len(P[j])
    R=[[False]*(Lj+1) for _ in range(Li+1)]
    R[0][0]=True
    for a in range(Li+1):
        for b in range(Lj+1):
            if not R[a][b]: continue
            hi,hj=hold(C0,P,i,a,retain),hold(C0,P,j,b,retain)
            if a<Li:
                x=P[i][a]
                if x!=hj and x!=hi: R[a+1][b]=True
            if b<Lj:
                y=P[j][b]
                if y!=hi and y!=hj: R[a][b+1]=True
    return R[Li][Lj]

def nine(C0,P,retain,cap=2_000_000,seed=0):
    n=len(P); L=[len(p) for p in P]
    rng=random.Random(seed)
    start=tuple([0]*n); goal=tuple(L)
    seen=set(); stack=[(start,None)]; parent={start:None}; nodes=0
    while stack:
        s,_=stack.pop()
        if s in seen: continue
        seen.add(s); nodes+=1
        if nodes>cap: return 'CAP',None,nodes
        if s==goal:
            path=[]; cur=s
            while parent[cur] is not None:
                prev,m=parent[cur]; path.append(m); cur=prev
            return 'SAT',path[::-1],nodes
        holds={}
        for m in range(n):
            h=hold(C0,P,m,s[m],retain)
            if h is not None: holds[h]=m
        moves=[]
        for m in range(n):
            if s[m]<L[m]:
                x=P[m][s[m]]
                if x not in holds:  # covers own hold too
                    moves.append(m)
        # heuristic: advance the panel furthest behind (fraction) last pushed = first popped
        moves.sort(key=lambda m:-(s[m]/L[m]))
        for m in moves:
            t=list(s); t[m]+=1; t=tuple(t)
            if t not in seen:
                if t not in parent: parent[t]=(s,m)
                stack.append((t,None))
    return 'UNSAT',None,nodes

if __name__=='__main__':
    wires=load_wires(); C0=[r[0] for r in wires]
    out={}
    for s in (1,2,3,16):
        P=[r[s:] for r in wires]
        for retain in (True,False):
            key=f'c{s} {"retain" if retain else "release"}'
            bad=[f'{NAMES[i]}-{NAMES[j]}' for i in range(9) for j in range(i+1,9) if not pair_path(C0,P,i,j,retain)]
            t=time.time()
            st,path,nodes=nine(C0,P,retain)
            o=dict(pairs_without_path=bad,nine_status=st,nodes=nodes,sec=round(time.time()-t,1))
            if st=='SAT':
                ok,_=replay_events(C0,P,[[m] for m in path],retain)
                o['replay_ok']=ok
                o['path_head']=[NAMES[m] for m in path[:60]]
                out.setdefault('_paths',{})[key]=path
            out[key]=o
            print(key,o if 'path_head' not in o else {k:v for k,v in o.items() if k!='path_head'},flush=True)
    json.dump(out,open('f3_eyes.json','w'))
