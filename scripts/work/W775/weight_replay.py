"""Third proof route for each slot and weakest affine center in every Eye cell.
Check an integer price/weight certificate by direct DP over physical slots.
Uses only the local machine's existing numpy, one thread.
"""
from common import *
import numpy as np
import subprocess

def check(B,ev,s,dr,j,expected):
    inp=f'82 {len(ev)} {int(s=="R")} {j+1}\n'+' '.join(map(str,slot(B)))+'\n'
    inp+=''.join(f'{g} {y} {dr[t]}\n' for g,y,t in ev)
    r=subprocess.run([GEN/'distance','--adapt','--proof'],input=inp,text=True,capture_output=True,check=True)
    prices,*vis,result,_=r.stdout.splitlines()
    assert list(map(int,result.split()))==expected
    v=np.array([list(map(int,z.split())) for z in vis],dtype=np.int64)
    assert sorted(map(tuple,v[:,:3]))==sorted((g,y,dr[t]) for g,y,t in ev)
    assert (v[:,3:]>=0).all()
    for g in range(83):assert (v[v[:,0]==g,3:].sum(0)<=10**6).all()
    m=np.arange(1,57,dtype=np.int64)
    M=np.arange(56)
    endpoint=np.array([((B.index(g)*j if j<82 else g*(j-81))+y)%82 for g,y,_ in v[:,:3]])
    # Reward for matching observations. At each new distance either put a
    # member there (advance count by one) or leave empty. At distance 81
    # the count must be m-1. Thus this DP literally optimizes over subsets.
    pat=np.array([L.ORD[s](m,state) for state in v[:,2]])
    for a,(A,price) in enumerate(zip(A_LIST,map(int,prices.split()))):
        dp=np.full((82,56,56),-10**8,dtype=np.int32);dp[:,:,0]=0
        for y in range(82):
            if y:
                dp[:,:,1:]=np.maximum(dp[:,:,1:],dp[:,:,:-1])
            for i in np.flatnonzero(v[:,1]==y):
                dp[endpoint[i],M,pat[i]]+=v[i,3+a]
        gain=dp[:,M,M]
        # exact floor of the same penalty, integer arithmetic throughout
        lower=int(v[:,3+a].sum()+np.min((125000*price)//m-gain,axis=1).sum()-125000*price*A)
        assert (lower+999999)//1000000==expected[a],(j,s,A,expected,lower)
    return list(map(int,prices.split()))

def main():
    before=time.monotonic()
    _,w,d=next(packets())
    rows=[]
    for r in json.loads((OUT/'adapt.json').read_text())['rows']:
        if r['packet']!='eye':continue
        i,f,s=r['stop'],r['frame'],r['sampler'];key,sig=L.NAMED[i]
        B=d[key];ev=trace(w,B,f)
        dr=L.draws(sig,max(t for g,y,t in ev)+1)
        centers={1}|{min(range(163),key=lambda j:r['all'][j][a]) for a in range(3)}
        for j in sorted(centers):
            expected=r['all'][j]
            prices=check(B,ev,s,dr,j,expected)
            rows.append([i,f,s,j,prices,expected])
            print(rows[-1],flush=True)
    save('weight_replay',dict(fields='stop frame sampler center prices_eighths bound',rows=rows,elapsed=time.monotonic()-before))
if __name__=='__main__':main()
