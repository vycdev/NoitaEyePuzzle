"""Audit the minimum by merging blocks from the negative proofs."""
from collections import Counter
import itertools
import json
from time import perf_counter,process_time

import frames
import streams
import run


def rgs(seq=(0,)):
    """Restricted growth strings instead of insertion into tuples."""
    if len(seq)==9:
        yield tuple(tuple(j for j,k in enumerate(seq) if k==v) for v in range(max(seq)+1))
    else:
        for i in range(max(seq)+2):
            yield from rgs(seq+(i,))


def merge(p):
    for i,j in itertools.combinations(range(len(p)),2):
        yield tuple(sorted([b for n,b in enumerate(p) if n not in (i,j)]+[tuple(sorted(p[i]+p[j]))]))


def independent_balance(basis,q):
    # Explicit column elimination gives a basis with unique rightmost
    # pivots. Delete independent singleton directions, leaving their
    # positions as flexible padding. Fix the LAST pivot of the rest.
    limit = sorted((82+i)//q for i in range(q))
    if max(Counter(zip(*basis)).values())>max(limit):
        return False,0
    active = [v for v in basis if sum(x!=0 for x in v)>1]
    core = [col for col in zip(*active) if any(col)]
    if not core or len(core)<=max(limit):
        return True,1
    assert (q**(len(active)-1)-1)//(q-1)<2_000_000
    tried = 0
    for word in itertools.product(range(q),repeat=len(active)-1):
        if next((x for x in word if x),0)!=1:
            continue
        tried += 1
        counts = [0]*q
        for col in core:
            v = sum(x*y for x,y in zip(word,col))%q
            counts[v] += 1
            if counts[v]>limit[-1]:
                break
        if all(a<=b for a,b in zip(sorted(counts),limit)):
            return True,tried
    return False,tried


def main():
    before,wall = process_time(),perf_counter()
    parts = sorted(rgs(),key=lambda p:(len(p),p))
    assert len(set(parts))==21147
    # Audit every listed failure. Verify one feasible partition at the
    # reported minimum using the original witness checker.
    src = json.loads((frames.OUT/'streams.json').read_text())
    assert len(src['cells'])==16
    msgs = frames.inputs()
    bases = frames.decks()
    totals = Counter()
    for machine in frames.MACHINES:
        name,f,u = machine
        s = 22 if f=='F2' else 24
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for q in (2,3):
            label = run.key(machine)+'_'+str(q)
            rec = src['cells'][label]
            neg = {parts[j] for j in rec['negative']}
            for p in neg:
                v = streams.explicit(y,q,s,82,p)
                ok,n = independent_balance(v,q)
                assert not ok
                totals['negative'] += 1
                totals['nontrivial'] += n>0
                totals['tried'] += n
                assert process_time()-before + src['cpu'] < 600
            covered = set(neg)
            for p in reversed(parts):
                if p in covered:
                    covered.update(merge(p))
            assert len(covered)==rec['covered']
            k = min(len(p) for p in parts if p not in covered)
            assert k==rec['lower']==rec['upper']
            p = parts[rec['passed'][0]]
            assert p not in covered and len(p)==k and [list(b) for b in p]==rec['first_partition']
            res,_ = streams.decide(y,q,s,82,p,streams.edge_rows(y,q,s,82))
            assert res['status']=='yes'
            totals['upper'] += 1
            print(label,k,round(process_time()-before,3),flush=True)
    print(totals)
    frames.save('stream_replay.json',dict(tests=totals,seconds=round(perf_counter()-wall,3),
                                         cpu=round(process_time()-before,3)))


if __name__=='__main__':
    main()
