"""Physical, reverse and SAT replay of prepared pair-2/9 cases."""
from common654 import data, cpu, allmoves, save, replace
from audit654 import read
from restore654 import all_ranks
import sys

def verify(p,r,z,x,y,hit):
    f,k,j,g,before,after,sig=hit
    assert sum(a!=b for a,b in zip(p['crib'][z][30:],before))in (1,2)
    assert before[:j-30]+before[j-29:]==after[:g-30]+after[g-29:]
    q=replace(p,z,p['crib'][z][:30]+before)
    fits,times=all_ranks(q,r,z,j,sig)
    assert {rank for rank,pos,token in fits if pos==j}=={x}
    assert (y,g,after[g-30]) in fits
    return dict(support=sorted(fits),timings=times,source=fits[x,j,before[j-30]],other=fits[y,g,after[g-30]])

def run(name):
    start=cpu()
    grids=data()
    out=[]
    for tag,z,x,y,_,_,h,*_ in read(name)['rows']:
        if not h: continue
        pair=2 if name=='prepcross' else tag
        p,r=grids[pair-1]
        moves,status=allmoves(pair,r)
        assert status=='EXHAUSTED'
        result=verify(p,dict(offers=moves),z,x,y,h)
        out.append(dict(pair=pair,panel=z,**result))
        print(pair,z,x,y,result['support'],cpu()-start,flush=True)
        save('verified_'+name+'.json',dict(cpu=cpu()-start,rows=out))
if __name__=='__main__': run(sys.argv[1])
