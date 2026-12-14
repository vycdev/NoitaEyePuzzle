import sys, json, time, random
sys.path.insert(0,'C:/Users/Vycto/eyeopus/W730')
from w730lib import *
from f3 import hold
def greedy(C0,P,retain,rng,policy):
    n=len(P); L=[len(p) for p in P]; s=[0]*n; path=[]
    while True:
        holds={}
        for m in range(n):
            h=hold(C0,P,m,s[m],retain)
            if h is not None: holds[h]=m
        moves=[m for m in range(n) if s[m]<L[m] and P[m][s[m]] not in holds]
        if not moves:
            return (all(s[m]==L[m] for m in range(n)), path, s)
        if policy=='behind':
            w=[(1.0-s[m]/L[m])**3+1e-3 for m in moves]
        else:
            w=[1.0]*len(moves)
        m=rng.choices(moves,weights=w)[0]
        s[m]+=1; path.append(m)
if __name__=='__main__':
    wires=load_wires(); C0=[r[0] for r in wires]
    out={}
    for s0 in (1,2,3,16):
        P=[r[s0:] for r in wires]
        for retain in (True,False):
            key=f'c{s0} {"retain" if retain else "release"}'
            rng=random.Random(730)
            tries=0; found=None; stuck=[]
            t=time.time()
            while tries<20000 and found is None:
                tries+=1
                ok,path,st=greedy(C0,P,retain,rng,'behind' if tries%2 else 'uniform')
                if ok: found=path
                elif len(stuck)<5: stuck.append(sum(st))
            o=dict(tries=tries,found=found is not None,sec=round(time.time()-t,1),stuck_progress=stuck)
            if found:
                ok,_=replay_events(C0,P,[[m] for m in found],retain); o['replay_ok']=ok
                out.setdefault('_paths',{})[key]=found
            out[key]=o; print(key,o,flush=True)
    json.dump(out,open('f3b_eyes.json','w'))
