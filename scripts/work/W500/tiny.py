"""Small finite comparisons for the nontrivial relaxations."""
import itertools as it
import time, json
from collections import Counter
import frontier, interleave, scatter, screen, pieces, replay


def frontier_oracle(raw,bs):
    inv={(len(y[:k]),frozenset(replay.edges(y[:k])))
         for _,_,_,y in pieces.windows(bs) for k in range(1,len(y)+1)}
    bycount={}
    for s in set(pieces.brute([raw])):
        v=sum(c in screen.V for c in s)
        for mask in range(1<<(len(s)-1)):
            bounds=[0]+[j for j in range(1,len(s)) if mask>>(j-1)&1]+[len(s)]
            if all((h-l,frozenset(replay.edges(s[l:h]))) in inv for l,h in zip(bounds,bounds[1:])):
                k=len(bounds)-1
                bycount[k]=min(bycount.get(k,len(raw)),v)
    return {k:v for k,v in bycount.items() if all(bycount[j]>v for j in bycount if j<k)}


def scatter_oracle(s,cuts,bodies,starts):
    rows=[[(name,j,b[j:j+h-l]) for name,b in bodies.items() for j in range(len(b)-(h-l)+1)]
          for l,h in zip(cuts,cuts[1:])]
    for trial in it.product(*rows):
        if any(j not in starts[name] and
               (i==0 or trial[i-1][0]!=name or trial[i-1][1]+len(trial[i-1][2])!=j)
               for i,(name,j,x) in enumerate(trial)):
            continue
        if replay.edges(sum((x for _,_,x in trial),[]))<=replay.edges(s):
            return True
    return False


def main():
    t=time.monotonic()
    hits=Counter()
    for i in range(200):
        r=screen.rng('tiny',i)
        bs={name:r.choices(range(5),k=6) for name in ['a','b']}
        raw='S'+''.join(r.choices('SNLAÄ',k=7))
        fit=frontier.advance(raw,frontier.matcher(bs))
        assert {k:v for k,(v,p) in fit.items()}==frontier_oracle(raw,bs)
        hits['fragments_min_'+str(min(fit))]+=1
        x=bs['a']+bs['b']
        s=''.join(r.choices('SKNL',k=9))
        expected=9
        for js in it.combinations(range(12),9):
            counts=Counter((j//4,x[j],c) for j,c in zip(js,s))
            maxcounts={}
            for (b,g,c),n in counts.items():
                maxcounts[b,g]=max(maxcounts.get((b,g),0),n)
            expected=min(expected,9-sum(maxcounts.values()))
        assert interleave.modal(s,x,4)[-1][-1]==expected>=interleave.pair_bound(s,x,4)[-1][3]
        hits['block_cost_'+str(expected)]+=1
        starts={name:[0,r.randrange(1,5)] for name in bs}
        args=(s[:6],[0,2,4,6],bs,starts)
        feasible=scatter_oracle(*args)
        assert bool(scatter.solve(*args)[2])==feasible==bool(scatter.chronological(*args)[0])
        hits['scatter_'+str(feasible)]+=1
    print(hits,time.monotonic()-t)
    (screen.OUT/'tiny.json').write_text(json.dumps(hits)+'\n')


if __name__=='__main__':
    main()
