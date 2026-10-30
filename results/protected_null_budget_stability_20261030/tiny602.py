"""Own exact enumeration of two explicitly named444 carriers, no oracle import."""
import collections,itertools,math
from fractions import Fraction
def cases():return [
 dict(name='positive_weight_variation',N=3,S=[[0,1,0,2]]*3,protect=[{0},{0},set()]),
 dict(name='disconnected_histograms',N=3,S=[[0,1,0,1],[0,2,0,2],[2,1,2,1]],protect=[{0,2},{3},{1}])]
def exact(c):
    S=c['S'];N=c['N'];states={};packets={}
    for P in itertools.permutations(range(N)):
        bases=[];valid=True
        for s,cover in zip(S,c['protect']):
            row=[P[a] if t in cover else None for t,a in enumerate(s)];known=collections.Counter(a for a in row if a is not None)
            if known-collections.Counter(s) or any(a is not None and a==b for a,b in zip(row,row[1:])):valid=False;break
            bases.append(row)
        if not valid:continue
        completed=[];counts=[];denominators=[];success=[]
        for s,row in zip(S,bases):
            remaining=collections.Counter(s)-collections.Counter(a for a in row if a is not None);pool=sorted(remaining.elements());free=[i for i,a in enumerate(row) if a is None]
            legal=[];allwords=set(itertools.permutations(pool))
            for word in sorted(allwords):
                out=row[:]
                for i,a in zip(free,word):out[i]=a
                if all(a!=b for a,b in zip(out,out[1:])):legal.append(tuple(out))
            # Separate indexed Fisher-Yates path enumerator, not the distinct-word counter.
            weighted=collections.Counter()
            for indices in itertools.product(*(range(j+1) for j in range(len(pool)-1,0,-1))):
                a=pool[:]
                for j,k in zip(range(len(pool)-1,0,-1),indices):a[j],a[k]=a[k],a[j]
                out=row[:]
                for i,v in zip(free,a):out[i]=v
                if all(a!=b for a,b in zip(out,out[1:])):weighted[tuple(out)]+=1
            total=math.factorial(len(pool));assert set(weighted)==set(legal)
            assert all(Fraction(v,total)==Fraction(1,len(allwords)) for v in weighted.values())
            completed.append(legal);counts.append(len(legal));denominators.append(len(allwords));success.append(Fraction(len(legal),len(allwords)))
        M=math.prod(counts);states[P]=dict(counts=counts,M=M,denominators=denominators,legal_attempt=[str(x) for x in success],cap3_success=str(math.prod(1-(1-q)**3 for q in success)))
        for packet in itertools.product(*completed):packets.setdefault(packet,[]).append(P)
    edges={P:collections.Counter() for P in states}
    for P in states:
        for a,b in itertools.product(range(N),repeat=2):
            q=list(P);q[a],q[b]=q[b],q[a];q=tuple(q)
            edges[P][q if q in states else P]+=1
        assert sum(edges[P].values())==N*N
    for P in states:
        for Q,n in edges[P].items():assert edges[Q][P]==n
    components=[];remaining=set(states)
    while remaining:
        start=min(remaining);todo=[start];seen=set()
        while todo:
            p=todo.pop()
            if p in seen:continue
            seen.add(p);todo.extend(edges[p].keys()-seen)
        components.append(sorted(seen));remaining-=seen
    masses={packet:sum(Fraction(1,len(states)*states[p]['M']) for p in pp) for packet,pp in packets.items()}
    tv=sum(abs(m-Fraction(1,len(packets))) for m in masses.values())/2
    def S2(packet):
        total=0
        for a,b in itertools.combinations(packet,2):
            d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
            if d==0 or d==min(len(a),len(b)):continue
            total+=sum(a[d+k]==b[d+k] for k in range(1,33) if d+k<min(len(a),len(b)))
        return total
    return dict(name=c['name'],states=[dict(P=list(p),**v) for p,v in sorted(states.items())],
      transition_ordered_counts=[dict(P=list(p),next=[dict(P=list(q),count=n) for q,n in sorted(v.items())]) for p,v in sorted(edges.items())],
      component_sizes=list(map(len,components)),annotated_outputs=sum(v['M'] for v in states.values()),packets=len(packets),
      ideal_stationary_packet_TV_from_uniform=str(tv),
      packet_S2_values=sorted({S2(packet) for packet in packets}),
      disconnected_identity_reachable_TV='0' if len(components)>1 else None,
      disconnected_identity_global_TV='1/2' if len(components)>1 else None,
      stable_observable='All sampled packets have the same per-body histogram and zero doubles; disconnected carrier also has S2=1 at every horizon, while global P/packet TV stays1/2.',
      probability_scope='Exact ideal-index iid kernel and indexed shuffle law only; literal production PRNG not asserted iid.')
