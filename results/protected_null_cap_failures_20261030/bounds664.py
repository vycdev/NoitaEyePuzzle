#!/usr/bin/env python3
"""Sharp no-replacement binary contrast bounds and finite residual toy checks."""
import itertools, json, math, pathlib
from collections import Counter

P = pathlib.Path(__file__).resolve().parent

def reduce_pairs(pairs):
    if not pairs:
        raise ValueError('empty cohort')
    transitions = Counter()
    s = m = u = 0
    for original, null in pairs:
        if type(original) is not int or original not in (0, 1):
            raise ValueError('missing or invalid original')
        if null is None:
            m += 1
            u += original
        elif type(null) is int and null in (0, 1):
            transitions[f'{original}{null}'] += 1
            s += original - null
        else:
            raise ValueError('invalid null')
    n = len(pairs)
    return {'attempted': n, 'completed': n-m, 'missing': m,
            'missing_original_sum': u, 'net_completed': s,
            'transitions': {x: transitions[x] for x in ('00','01','10','11')},
            'bounds_numerators': [s+u-m, s+u], 'bounds': [(s+u-m)/n,(s+u)/n]}

def feasible(permutation, left, right):
    x = (left,) + permutation + (right,)
    return all(a != b for a,b in zip(x,x[1:]))

def main():
    checked = 0
    for n in range(1, 6):
        for originals in itertools.product((0,1), repeat=n):
            for nulls in itertools.product((0,1,None), repeat=n):
                pairs=list(zip(originals,nulls)); r=reduce_pairs(pairs)
                missing=[i for i,x in enumerate(nulls) if x is None]
                outcomes=[]
                for fill in itertools.product((0,1), repeat=len(missing)):
                    copy=list(nulls)
                    for i,v in zip(missing,fill): copy[i]=v
                    outcomes.append(sum(a-b for a,b in zip(originals,copy)))
                assert [min(outcomes),max(outcomes)]==r['bounds_numerators']
                checked += 1
    assert reduce_pairs([(1,0)]*27+[(0,0)]*228+[(0,None)])['bounds_numerators']==[26,27]
    cases=[]
    for pool in ((0,0),(0,1),(0,0,1),(0,1,2),(0,0,1,1)):
        for left,right in itertools.product(range(3), repeat=2):
            # Distinguishable draws have uniform order; duplicate value sequences retain multiplicity.
            labelled=list(itertools.permutations(range(len(pool))))
            hits=sum(feasible(tuple(pool[i] for i in order),left,right) for order in labelled)
            unique=set(itertools.permutations(pool))
            q2=sum(feasible(v,left,right) for v in unique)/len(unique)
            q=hits/len(labelled)
            assert abs(q-q2)<1e-15
            A=3
            failures=sum(all(not feasible(tuple(pool[i] for i in order),left,right) for order in orders) for orders in itertools.product(labelled,repeat=A))
            assert abs(failures/len(labelled)**A-(1-q)**A)<1e-12
            cases.append({'pool':pool,'neighbors':[left,right],'q':q,'cap':A,'fail_probability':(1-q)**A})
    assert any(c['q']==0 for c in cases) and any(c['q']==1 for c in cases) and any(0<c['q']<1 for c in cases)
    for bad in ([],[(None,0)],[(0,2)]):
        try: reduce_pairs(bad)
        except ValueError: pass
        else: raise AssertionError('bad input accepted')
    out={'status':'PASS','exhaustive_cohorts':checked,'toy_cases':cases,'historical_646_numerators':[26,27], 'scope':'independent residual rejection only; no inference about full-size permutation mixing'}
    (P/'BOUNDS_TOY.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__': main()
