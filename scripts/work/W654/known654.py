"""For each swap event eliminate other-move fits at the true gap."""
from collections import Counter
from common654 import data, cpu, solve, save, replace
from swap654 import join
from continuations import packet
from restore654 import all_ranks
import forward654 as f

def apply(p,h):
    j,t,g,y,sig=h
    return packet(solve.change(solve.change(p,(0,j,t)),(4,g,y)),sig)

def try_one(p,m):
    r=p['crib'][7]
    q=replace(p,7,r[:30])
    # Quickly rule out all events also accepting the original full text.
    if f.clean(p['crib'],p['glyphs'],m,27): return 'clean'
    words=[tuple(r[:j]+r[j+1:]) for j in (32,33)]
    result=f.solve_panel(q['crib'],p['glyphs'],7,words,m,27,30)
    return [32+z for z in range(2) if not any(i==z and g==32+z for i,g,t in result)]

def probe(p,r,x,hits):
    outcomes=Counter()
    for i,h in enumerate(hits):
        q=apply(p,h)
        a=try_one(q,r['offers'][2-x])
        if a=='clean': outcomes['clean']+=1
        elif a:
            return dict(counts=outcomes,index=i,hit=[*h[:4],list(h[4])],gaps=a)
        else: outcomes['both']+=1
    return dict(counts=outcomes)

def run():
    start=cpu()
    p,r=data()[8]
    obj={}
    for x in (1,2):
        hits,_=join(p,r,x,False)
        try:
            result,t=solve.timed(probe,p,r,x,hits,limit=30)
        except TimeoutError:
            print('cap',x,flush=True)
            obj[x]=dict(status='UNKNOWN')
            continue
        print(x,t,result,flush=True)
        if 'index' in result:
            h=hits[result['index']]
            q=apply(p,h)
            j=result['gaps'][0]
            fits,times=all_ranks(q,r,7,j,h[-1])
            assert {rank for rank,pos,token in fits if pos==j}=={x}
            assert (3-x,65-j,q['crib'][7][j]) in fits
            result.update(support=sorted(fits),timings=times,knownGap=j,
                originalKey=fits[x,j,q['crib'][7][j]],rivalKey=fits[3-x,65-j,q['crib'][7][j]])
        obj[x]=result|dict(cpu=t)
        save('known.json',dict(cpu=cpu()-start,rows=obj))
        if 'index' in result: break
if __name__=='__main__': run()
