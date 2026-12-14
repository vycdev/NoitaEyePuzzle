"""Look for a shift without adjacent equalities, first at fixed space mask."""
from collections import Counter
from itertools import permutations, product
from common654 import data, cpu, solve, save, replace
from join654 import index
from double654 import refit
from lock654 import full, synth

def smooth(a,prior):
    return all(x!=y for x,y in zip([prior]+a,a))

def test(p,r,x,fixed_mask,stats,start):
    q=solve.change(p,(5,33,1))
    m,n=r['offers'][x-1],r['offers'][2-x]
    assert all(not any(a==b==26 for a,b in zip(row,row[1:])) for row in q['crib'][1:])
    A=index(q,m,False)
    B=index(q,n,False)
    base=q['crib'][0][30:]
    prior=q['crib'][0][29]
    mask=[u==26 for u in base]
    seen=set()
    pairs=sorted(permutations(range(6),2),key=lambda jg:(3 not in jg,abs(jg[0]-jg[1]),jg))
    for code in sorted(A.keys()&B.keys()):
        for left,right in product(A[code],B[code]):
            left,right=full(left),full(right)
            for j,g in pairs:
                stats['attempts']+=1
                if cpu()-start>27: return
                for one,two,sig in synth(m,n,left,right,code,j,g,base):
                    if cpu()-start>27: return
                    stats['emitted']+=1
                    if not smooth(one,prior) or not smooth(two,prior): continue
                    if fixed_mask and any([u==26 for u in row]!=mask for row in [one,two]): continue
                    k=(tuple(one),j,sig)
                    if k in seen: continue
                    seen.add(k)
                    stats['checked']+=1
                    edited=replace(q,0,q['crib'][0][:30]+one)
                    clean,fits=refit(edited,r,sig,30+j)
                    if clean!=[x] or any(v!=x and pos==30+j for v,pos,t in fits): continue
                    assert (3-x,g+30,two[g]) in fits
                    return dict(sig=list(sig),source=x,other=3-x,trueGap=30+j,gap=30+g,token=two[g],
                                before=one,after=two,clean=clean,support=sorted(fits),
                                keyA=fits[x,j+30,one[j]],keyB=fits[3-x,g+30,two[g]])
    stats['complete']=1

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    for fixed_mask in [True,False]:
        for x in (1,2):
            stats=Counter()
            try: hit,t=solve.timed(test,p,r,x,fixed_mask,stats,cpu(),limit=30)
            except TimeoutError: hit,t=None,'UNKNOWN'
            print(fixed_mask,x,t,stats,bool(hit),flush=True)
            obj[str((fixed_mask,x))]=dict(stats=stats,cpu=t,witness=hit)
            save('smooth.json',dict(cpu=cpu()-start,runs=obj))
            if hit: return
if __name__=='__main__': run()
