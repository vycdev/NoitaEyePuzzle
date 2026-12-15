"""Repeat the first pass under its original cap and verify the closed cells."""
from common827 import W,old,tiny,packets,save,check,time

def small():
    n=passed=0
    capped=False
    for b,s,q,w,k,limit,want in tiny(3,3,2,range(3)):
        before=old.solve(b,s,q,w,0,k,limit)
        replay=check(b,s,q,w,k,limit)
        assert before[0]==replay[0]==want
        if not want: assert before[1:3]==replay[1:3]
        if before[1] and not capped:
            assert old.solve(b,s,q,w,0,k,limit,cap=0)[0]==check(b,s,q,w,k,limit,cap=0)[0]==-1
            capped=True
        n+=1
        passed+=want
    assert capped and [n,passed]==W.load('sparse')['tiny']
    return [n,passed]

def main():
    cpu=time.process_time
    start=cpu()
    summary=dict(tiny=small())
    summary.update(tiny_cpu=cpu()-start)
    print(summary,flush=True)
    stats=summary['packets']={}
    for name,laws,obs in packets():
        hist=[row for row in W.load('sparse')['packets'][name]['cells'] if row[2]==5]
        start=cpu()
        results=[]
        for m,(b,s,q) in enumerate(laws):
            for f in [1,3]:
                z=old.solve(b,s,q,obs,f,5)
                results.append([m,f,5,*z])
        assert results==hist and len(hist)==12
        mid=cpu()
        cells=[]
        for m,f,k,*z in results:
            if z[0]==0:
                v=check(*laws[m],[w[f:] for w in obs],5)[:4]
                assert v[:3]==z[:3]
            else:
                assert z[0]==-1 and z[1]==500000
                v=None
            cells.append(dict(m=m,f=f,old=z,replay=v))
        stats[name]=dict(cpu=[mid-start,cpu()-mid],cells=cells)
        print(name,sum(x['replay'] is None for x in cells),stats[name]['cpu'],flush=True)
        save('first',summary)
if __name__=='__main__':main()
