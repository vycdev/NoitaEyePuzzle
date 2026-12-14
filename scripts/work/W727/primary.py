"""Common delays. The two traversals share only verified inputs and the decision rule."""
from collections import Counter
import signal
from model import *

N = 65536
LENGTH = N+140*LIMIT


def exact_early(idx,tape,bar,words):
    # First simultaneous horizon where this specific clique finder suffices.
    # No claim of optimality of the proof length or of feasibility earlier.
    g = [0]*83
    found = {}
    lists = [list(trace(idx.event,0,bar,w)) for w in words]
    for h in range(1,max(map(len,words))+1):
        for row in lists:
            if len(row)>=h:
                x,_,s = row[h-1]
                g[x] |= s
        seed = clique(undirected(g))
        for k in WIDTH:
            if k not in found and pop(seed)>k:
                independent_g = graph(lambda *a:sequential(tape,*a),0,bar,[w[:h] for w in words])
                verify(independent_g,k,seed,b'')
                found[k] = dict(horizon=h,vertices=list(vertices(seed)))
        if len(found)==len(WIDTH):
            break
    return found


def primary_tail(idx,t,x,group):
    directed = [0]*83
    peak = 0
    for w in group:
        last = t
        for y,j,m in trace(idx.event,t,x,w[1:]):
            directed[y] |= m
            peak = max(peak,j-last)
            last = j
    return undirected(directed),peak


def chron_tail(tape,t,x,group):
    # Independent forward stream, maintaining edges at both endpoints as we go.
    rows = [0]*83
    peak = 0
    for w in group:
        i,prev = t,x
        for y in w[1:]:
            assert y != prev
            seen = set()
            j = i
            while j<len(tape) and j<i+LIMIT and tape[j]!=y:
                if tape[j]!=prev:
                    seen.add(tape[j])
                j += 1
            if j==len(tape) or j==i+LIMIT:
                raise OverflowError
            for z in seen:
                rows[z] |= 1<<y
                rows[y] |= 1<<z
            peak = max(peak,j+1-i)
            i,prev = j+1,y
    return tuple(rows),peak


def attach(base,starts):
    rows = list(base)
    for x,s in starts:
        rows[x] |= s
        for y in vertices(s & ~base[x]):
            rows[y] |= BITS[x]
    return tuple(rows)


def run(idx,tape,words,bar):
    groups = {w[0]:[z for z in words if z[0]==w[0]] for w in words}
    early = exact_early(idx,tape,bar,words)
    cache = {}
    known = {}
    distribution = Counter()
    seen_graphs = set()
    d = 0
    peak = intervals = varied = nodes = 0
    total = {k:Counter() for k in WIDTH}
    sha = hashlib.sha256()
    while d<N:
        # Indexed grouping by the common first-hit tuple, separately checked
        # by consuming proposals until all first labels have occurred.
        hits = {}
        direct = {}
        for x in groups:
            hits[x] = idx.event(d,bar,x)[0]
            direct[x] = sequential(tape,d,bar,x)[0]
        assert hits == direct
        stop = min(N,min(hits.values()))
        assert stop>d
        intervals += 1
        for x,j in hits.items():
            peak = max(peak,j-d)
            if x not in cache or cache[x][0]!=j:
                g,p = primary_tail(idx,j,x,groups[x])
                check,q = chron_tail(tape,direct[x],x,groups[x])
                assert (g,p) == (check,q)
                cache[x] = (j,g,check)
                peak = max(peak,p)
        # Reconstruct the union in a different order.
        base = tuple(0 for _ in range(83))
        for x in groups:
            base = tuple(a|b for a,b in zip(base,cache[x][1]))
        alt = [0]*83
        for i in range(83):
            for x in reversed(list(groups)):
                alt[i] |= cache[x][2][i]
        assert tuple(alt) == base
        # For chronological replay keep the fixed part of each first gap,
        # then prepend proposals one at a time down to d.
        for x in groups:
            j,s = sequential(tape,stop-1,bar,x)
            assert j==hits[x]
            for z in vertices(s):
                alt[x] |= 1<<z
                alt[z] |= 1<<x
        graphs = set()
        for u in range(stop-1,d-1,-1):
            if u<stop-1 and tape[u]!=bar:
                y = tape[u]
                for x in groups:
                    assert y!=x
                    alt[y] |= 1<<x
                    alt[x] |= 1<<y
            starts = []
            for x,j in hits.items():
                end,s = idx.event(u,bar,x)
                assert end==j
                starts.append((x,s))
            g = attach(base,starts)
            assert g == tuple(alt)
            graphs.add(g)
            if g not in known:
                assert all(not (g[v]>>v)&1 for v in range(83))
                q = clique(g)
                certs = {}
                for k in WIDTH:
                    verdict,log = proof(g,k,q,2000000-sum(len(v[1]) for v in certs.values()))
                    if verdict=='no':
                        verify(alt,k,q,log)
                    certs[k] = (verdict,log)
                    nodes += len(log)
                edges = sum(map(pop,g))//2
                digest = hashlib.sha256(b''.join(a.to_bytes(11,'little') for a in g)).digest()
                known[g] = (q,edges,{k:v[0] for k,v in certs.items()},digest)
            q,edges,verdicts,digest = known[g]
            sha.update(u.to_bytes(2,'little')+digest)
            if u==0:
                exact = dict(clique=list(vertices(q)),edges=edges,decisions=verdicts,
                             sha256=digest.hex(),early=early)
            else:
                seen_graphs.add(g)
                distribution[pop(q)] += 1
                for k in WIDTH:
                    total[k][verdicts[k]] += 1
        varied += len(graphs)>1
        d = stop
    assert sum(distribution.values())==N-1
    return dict(exact=exact,delays=total,delay_cliques=distribution,wait=peak,
                intervals=intervals,initial_variations=varied,branches=nodes,
                distinct_graphs=len(known),distinct_delayed=len(seen_graphs),
                all_graphs_digest=sha.hexdigest(),
                edges=[min(y[1] for y in known.values()),max(y[1] for y in known.values())])


def main():
    before = time.process_time()
    start_clock = time.perf_counter()
    # Abort without credit if the two traversals even jointly reach 20 CPU minutes.
    signal.setitimer(signal.ITIMER_PROF,1200)
    assert (OUT/'controls.json').exists()
    inputs = panels()
    result = []
    for n in STOPS:
        for pack in (False,True):
            tape = proposals(n,pack,LENGTH)
            copy = independent(n,pack,LENGTH)
            assert tape==copy
            idx = Indexed(tape)
            for frame in (1,3):
                stats = run(idx,copy,[row[frame:] for row in inputs],-1 if frame==1 else 5)
                print(n,pack,frame,stats['exact']['edges'],len(stats['exact']['clique']),
                      stats['delays'],stats['distinct_graphs'],stats['wait'],
                      round(time.process_time()-before,2),flush=True)
                result.append(dict(stop=n,pack=pack,frame=frame,**stats))
    save('primary',dict(rows=result,cpu=time.process_time()-before,wall=time.perf_counter()-start_clock))


if __name__=='__main__':
    main()
