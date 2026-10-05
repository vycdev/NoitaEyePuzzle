"""Independent exhaustive audit of a synthetic designated-cycle lower bound."""
import importlib.util
import itertools
import json
from pathlib import Path

PRODUCER = Path('results/hold_assignment_bound_design_v1/bound_design.py')


def partitions(items):
    """Enumerate each set partition once by anchoring the least remaining item."""
    items=tuple(items)
    if not items:
        yield ()
        return
    anchor=items[0]
    tail=items[1:]
    for size in range(len(tail)+1):
        for extra in itertools.combinations(tail,size):
            block=(anchor,)+extra
            chosen=set(block)
            rest=tuple(x for x in items if x not in chosen)
            for suffix in partitions(rest):
                yield (block,)+suffix


def direct_cycle(block,times):
    """Literal minimum translated-residue union for a cycle of |block|."""
    length=len(block)
    if length==1:
        return len({t % length for t in times[block[0]]})
    best=length+1
    for rest in itertools.permutations(range(1,length),length-1):
        addresses=(0,)+rest
        union=set()
        for label,address in zip(block,addresses):
            union.update((t-address)%length for t in times[label])
        best=min(best,len(union))
    return best


def direct_global(labels,times):
    best=len(labels)+1
    for part in partitions(labels):
        score=sum(direct_cycle(block,times) for block in part)
        best=min(best,score)
    return best


def load_candidate():
    spec=importlib.util.spec_from_file_location('hold_bound_candidate',PRODUCER)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run():
    candidate=load_candidate()
    nonempty=[frozenset(s) for r in range(1,4) for s in itertools.combinations((0,1,2),r)]
    cases=0; block_checks=0; dp_checks=0; max_t=0
    for n in range(1,5):
        labels=tuple(range(n))
        for chosen_sets in itertools.product(nonempty,repeat=n):
            times={x:set(chosen_sets[x]) for x in labels}
            exact=direct_global(labels,times)
            # Independently validate the Cauchy floor against every literal block.
            for mask in range(1,1<<n):
                block=tuple(x for x in labels if mask>>x&1)
                for length in range(len(block),n+1):
                    floor=candidate.pair_union_lower(block,times,length)
                    # The exact per-cycle enumeration is defined for L >= block size,
                    # allowing unused addresses to stand for anonymous labels.
                    best=length+1
                    for tail in itertools.permutations(range(1,length),len(block)-1):
                        addresses=(0,)+tail
                        union=set()
                        for x,a in zip(block,addresses):
                            union.update((t-a)%length for t in times[x])
                        best=min(best,len(union))
                    if floor>best:
                        raise RuntimeError(('pair floor exceeds literal cycle optimum',n,times,block,length,floor,best))
                    block_checks+=1
            for k in (2,8):
                bound,_=candidate.pairwise_distinct_bound(labels,times,designated_count=k)
                if bound>exact:
                    raise RuntimeError(('DP bound exceeds literal global optimum',n,times,k,bound,exact))
                dp_checks+=1
            cases+=1
            max_t=max(max_t,n)
    # Independent strict/improvement toy calculations, not copied from producer oracle.
    labels12=tuple(range(12)); singleton={x:{0} for x in labels12}
    b12,_=candidate.pairwise_distinct_bound(labels12,singleton)
    if b12!=8: raise RuntimeError(('N12 designated floor mismatch',b12))
    if direct_global(tuple(range(1,5)),{x:{0} for x in range(1,5)})!=4:
        raise RuntimeError('four-heavy comparator toy mismatch')
    return {'status':'PASS','exhaustive_cases':cases,'direct_partition_oracle':'Enumerated all partitions, and for each block all injective relative addresses after fixing one rotational gauge.','pair_floor_vs_literal_cycle_checks':block_checks,'DP_vs_direct_exact_checks':dp_checks,'designated_counts_checked':[2,8],'event_set_family':'Every nonempty subset of {0,1,2}, assigned independently to every label, n=1..4.','fixed_N12_new_bound':b12,'scope':'Synthetic finite soundness audit only; no actual inputs or source data.'}

if __name__=='__main__': print(json.dumps(run(),indent=2))
