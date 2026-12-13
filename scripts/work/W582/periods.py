from audit import *
from phases import cross


def branching(graph,budget):
    if budget<0:return None
    if not graph:return set()
    # A greedy matching is a valid lower bound, even for an odd cycle.
    used = set()
    for a,b in graph:
        if a not in used and b not in used:
            used.update((a,b))
            if len(used)>2*budget:return None
    counts = Counter(itertools.chain(*graph))
    v = max(counts,key=counts.get)
    nb = {x+y-v for x,y in graph if v in (x,y)}
    # On a single isolated edge either endpoint is sufficient.
    for delete in ([{v}] if len(nb)==1 else [{v},nb]):
        if len(delete)>budget:continue
        rest = [(i,j) for i,j in graph if i not in delete and j not in delete]
        ans = branching(rest,budget-len(delete))
        if ans is not None:return ans|delete
    return None


def satisfiable(graph,matching):
    # Every feasible cover takes exactly one of each matched edge.
    # An unpaired endpoint is unavailable. Test implications by bit closure.
    var = {v:2*i+k for i,pair in enumerate(matching) for k,v in enumerate(pair)}
    reach = [1<<i for i in range(40)]
    for x,y in graph:
        a,b = var.get(x),var.get(y)
        if a is None and b is None:return False
        if a is None:a=b
        if b is None:b=a
        reach[a^1]|=1<<b
        reach[b^1]|=1<<a
    for j in range(40):
        for i in range(40):
            if reach[i]>>j&1:reach[i]|=reach[j]
    return not any((reach[i]>>(i^1)&1) and (reach[i^1]>>i&1) for i in range(0,40,2))


def main():
    start = time.perf_counter()
    match = json.loads((OUT/"phases.json").read_text())["proof"]["0"]["matching"]
    xs,first,last = [],[],[]
    for w in inputs():
        first.append(w[0])
        xs.extend((i,a,b) for i,(a,b) in enumerate(zip(w[1::2],w[2::2])))
        if len(w)%2==0:last.append(((len(w)-1)//2-1,w[-1]))
    candidates = cross(xs)
    m = len(xs)
    result = {}
    assert len(match)==20 and len(set(itertools.chain(*match)))==40
    for margins in [False,True]:
        valid = {}
        for d in range(68):
            def phase(t):return t%d if d else t
            graph = {(i,j) for delta,i,j in candidates if phase(delta)==0}
            if margins:
                for i,(t,a,b) in enumerate(xs):
                    for j,v in enumerate(first):
                        if phase(t)==0 and a==v:graph.add((i,m+j))
                    for j,(k,v) in enumerate(last):
                        if phase(t)==phase(k) and b==v:graph.add((i,m+len(first)+j))
            # Independent per-role bucket construction.
            left,right = defaultdict(set),defaultdict(set)
            for i,(t,a,b) in enumerate(xs):
                left[phase(t),a].add(i)
                right[phase(t+1),b].add(i)
            if margins:
                for j,v in enumerate(first):right[0,v].add(m+j)
                for j,(k,v) in enumerate(last):left[phase(k+1),v].add(m+len(first)+j)
            # Singletons at opposite margins cannot contact each other.
            assert graph=={(min(i,j),max(i,j)) for key in left for i in left[key]
                           for j in right[key] if min(i,j)<m}
            assert all(tuple(sorted(t)) in graph for t in match)
            sat = satisfiable(graph,match)
            witness = branching(sorted(graph),20)
            assert sat==(witness is not None)
            if sat:
                assert len(witness)==20 and all(i in witness or j in witness for i,j in graph)
                valid[d]=sorted(witness)
        print(margins,list(valid))
        result[str(margins)] = valid
    result["seconds"] = time.perf_counter()-start
    (OUT/"periods.json").write_text(json.dumps(result,indent=1)+"\n")


if __name__=="__main__":
    from collections import defaultdict
    main()
