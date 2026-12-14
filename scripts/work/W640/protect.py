"""Audit agreement, compute all minimal protection sets, and refit the witnesses."""
from collections import Counter
from time import process_time as cpu
from unittest.mock import patch
from pysat.solvers import Solver
import trial,maps,rivals
from inputs import out,save
from patterns import minimal,signatures
from screen640 import data,compare
from multiple import cells,applied
from continuations import packet,observed

def bits(x): return [i for i in range(x.bit_length()) if x>>i&1]

def protection(cs,counts):
    labels=[x for x,n in counts]
    roots=minimal(labels)
    trusted=[0]
    for mask in roots:
        trusted=minimal({s|1<<j for s in trusted for j in bits(mask)})
    for s in trusted:
        assert all(m&s for m in labels)
        for j in bits(s):
            assert any(m&s==1<<j for m in labels)
    # No hitting set exists outside the upper closure of these minima.
    with Solver(name='g4') as sat:
        for m in labels: sat.add_clause([j+1 for j in bits(m)])
        for s in trusted: sat.add_clause([-j-1 for j in bits(s)])
        assert sat.solve() is False
    return dict(total=sum(n for x,n in counts),distinct=len(labels),roots=roots,
                minimal_changes=[[cs[j] for j in bits(m)] for m in roots],
                trusted=[[cs[j] for j in bits(s)] for s in trusted],
                union=[cs[j] for j in range(len(cs)) if any(x>>j&1 for x in labels)])

def main():
    start=cpu()
    p,r=data()[4]
    cs=cells(p)
    sigs=signatures(p,r)
    base=bytes(p['crib'][i][j] for i,j in cs)
    objs=[]
    times=[]
    for mode in ('forward','reverse'):
        a=trial.read(out/f'patterns_{mode}.json')
        times.append([a.pop('cpu'),max(row[2] for runs,*_ in a['runs'] for row in runs)])
        for runs,*_ in a['runs']:
            for row in runs: row.pop()
        objs.append(a)
    assert objs[0]==objs[1]
    assert sum(t for t,_ in times)<1500
    assert sigs[a['original']['index']]==observed(p)
    allsets=protection(cs,a['masks'])
    drawn=protection(cs,a['original']['counts'])
    wrong=Counter()
    nearest=Counter()
    ties=preserved=0
    for results,k,s,hist in a['runs']:
        assert results[1][0]==k+sum(n for _,n in hist)
        wrong.update(dict(hist))
        ties+=k
        preserved+=s
        nearest[hist[0][0] if hist else 'never']+=1
    assert wrong[3]==len(a['three']) and sum(wrong.values())==allsets['total']
    examples=[]
    for mask in allsets['roots']:
        z,w=a['examples'][str(mask)]
        assert bits(mask)==[j for j,t in enumerate(w) if base[j]!=t]
        q=packet(p,sigs[z])
        keys=[]
        for grid in (q,applied(q,cs,w)):
            hits={}
            for j,m in enumerate(r['offers'],1):
                f,_,_=compare(grid,m,h=None)
                if f: hits[j]=f[None]
            assert list(hits)==[len(keys)+1]
            keys.append(hits)
        examples.append(dict(index=z,mask=mask,sig=list(sigs[z]),keys=keys))
    result=dict(times=times,total=allsets,drawn=drawn,wrong=wrong,ties=ties,preserved=preserved,
                nearest=nearest,examples=examples,cpu=cpu()-start)
    save('protection.json',result)
    print({k:v for k,v in result.items() if k!='examples'})
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
