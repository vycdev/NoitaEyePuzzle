"""Independent Python recount from the sealed Stage1 projection, no Eye source reopen."""
from na1058_common import *

def components(arrows):
    adj={i:set() for i in range(83)}
    for row in arrows:
        for a,b in row:adj[a].add(b);adj[b].add(a)
    out=[];todo=set(range(83))
    while todo:
        stack=[min(todo)];todo.remove(stack[0]);got=[]
        while stack:
            a=stack.pop();got.append(a)
            for b in adj[a]&todo:todo.remove(b);stack.append(b)
        out.append(sorted(got))
    return sorted(out,key=lambda x:(-len(x),x))

def paths(row):
    graph=dict(row);incoming={b:a for a,b in row};todo=set(graph)|set(incoming)
    open_paths=[];cycles=[]
    while todo:
        # Find the full weak component first, then classify by its indegrees.
        root=min(todo);part={root};queue=[root]
        for a in queue:
            for b in [graph.get(a),incoming.get(a)]:
                if b is not None and b not in part:part.add(b);queue.append(b)
        todo-=part;starts=part-set(incoming)
        p=[min(starts) if starts else min(part)]
        while p[-1] in graph and graph[p[-1]]!=p[0]:p.append(graph[p[-1]])
        if starts:open_paths.append(p)
        else:cycles.append(p)
    return dict(domain=len(row),fixed=sorted(a for a,b in row if a==b),
                cycles=sorted(map(len,cycles)),paths=sorted(len(p)-1 for p in open_paths))

def nc(hits,skip_named):
    special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    def named(h):return (h['i'],h['j'],h['s'],h['u'],h['n']) in special
    defined=bad=0
    for a,b in itertools.combinations(hits,2):
        if skip_named and named(a) and named(b):continue
        f=dict(a['arrows']);g=dict(b['arrows'])
        for x in range(83):
            fg=f.get(g.get(x));gf=g.get(f.get(x))
            if fg is not None and gf is not None:defined+=1;bad+=fg!=gf
    return dict(defined=defined,noncommuting=bad)

def cycle_count(hits):
    adjacency=collections.defaultdict(list)
    for idx,h in enumerate(hits):
        adjacency[h['i']].append((h['j'],h['s'],h['t'],h['d'],2*idx))
        adjacency[h['j']].append((h['i'],h['u'],h['v'],-h['d'],2*idx+1))
    unique=set()
    def canonical(word):
        inv=tuple(z^1 for z in word[::-1]);w=tuple(word)
        return min([w[i:]+w[:i] for i in range(len(w))]+[inv[i:]+inv[:i] for i in range(len(inv))])
    def visit(root,at,vertices,shift,interval,word):
        for target,start,end,d,code in adjacency[at]:
            if word and code==(word[-1]^1):continue
            lo=max(interval[0],start-shift);hi=min(interval[1],end-shift)
            if lo>=hi:continue
            w=word+[code]
            if target==root:
                if len(w)>=2 and shift+d==0:unique.add(canonical(w))
            elif target not in vertices and len(w)<8:
                visit(root,target,vertices|{target},shift+d,(lo,hi),w)
    for root in range(9):visit(root,root,{root},0,(-10000,10000),[])
    return dict(total=len(unique),by_depth={str(k):v for k,v in collections.Counter(map(len,unique)).items()})

def recount(hits,saved):
    arrowrows=[h['arrows'] for h in hits]
    assert components(arrowrows)==saved['union_components']
    checks=[]
    for i,h in enumerate(hits):
        z=paths(h['arrows']);old=saved['maps'][i]
        assert z['domain']==old['domain'] and z['fixed']==old['fixed']
        assert z['cycles']==sorted(map(len,old['closed_cycles']))
        assert z['paths']==sorted(len(p)-1 for p in old['open_paths'])
        checks.append(z)
    comm=nc(hits,True)
    assert comm==dict(defined=saved['defined_commutations'],noncommuting=saved['noncommuting'])
    closures=cycle_count(hits)
    assert closures['total']==saved['closures']['total']
    assert closures['by_depth']==saved['closures']['by_depth']
    return dict(passages=len(hits),components=components(arrowrows),maps=checks,
                legacy_extras_commutation=comm,all_pair_commutation=nc(hits,False),closures=closures)

def certify(hits,certificate,commutator=False):
    if not certificate['word']:return None
    generators=[]
    for h in hits:
        generators.append(dict(h['arrows']));generators.append({b:a for a,b in h['arrows']})
    arrows=[]
    for x in range(83):
        y=x
        for j in certificate['word']:
            y=generators[j].get(y)
            if y is None:break
        if y is not None:arrows.append([x,y])
    assert arrows==certificate['arrows']
    fixed=[a for a,b in arrows if a==b];moved=[[a,b] for a,b in arrows if a!=b]
    assert len(fixed)>=(1 if commutator else 2) and moved
    if commutator:
        a,b,c,d=certificate['word'];assert c==(a^1) and d==(b^1)
    return dict(word=certificate['word'],fixed=fixed,moved=moved,arrows=arrows)

def merged_geometry(hits):
    # Interval connected components, independently of the primary sorted fold.
    remaining=set(range(len(hits)));out=[];conflicts=[]
    while remaining:
        seed=min(remaining);component={seed};queue=[seed];remaining.remove(seed)
        for i in queue:
            a=hits[i]
            for j in sorted(remaining):
                b=hits[j]
                if (a['i'],a['j'],a['d'])==(b['i'],b['j'],b['d']) and max(a['s'],b['s'])<=min(a['t'],b['t']):
                    component.add(j);queue.append(j)
            remaining-=component
        group=[hits[i] for i in sorted(component)];first=group[0];lo=min(h['s'] for h in group);hi=max(h['t'] for h in group)
        out.append(dict(first,s=lo,t=hi,u=lo+first['d'],v=hi+first['d'],n=hi-lo))
        arrows=set(tuple(p) for h in group for p in h['arrows'])
        forward=collections.defaultdict(set);inverse=collections.defaultdict(set)
        for a,b in arrows:forward[a].add(b);inverse[b].add(a)
        bad_in={str(a):sorted(bs) for a,bs in forward.items() if len(bs)>1}
        bad_out={str(b):sorted(as_) for b,as_ in inverse.items() if len(as_)>1}
        if bad_in or bad_out:conflicts.append(dict(members=sorted(component),pair=[first['i'],first['j']],offset=first['d'],domain_conflicts=bad_in,range_conflicts=bad_out))
    return dict(windows=len(out),closures=cycle_count(out),inconsistent_unions=conflicts,
                warning='These are coordinate-union closures, not valid merged partial permutations. No conflicting arrow is overwritten for a group claim.')

def affine_pair_witness(hits):
    for i,j in itertools.combinations(range(len(hits)),2):
        f=dict(hits[i]['arrows']);g=dict(hits[j]['arrows'])
        shared=sorted(f.keys()&g.keys());same=[a for a in shared if f[a]==g[a]];different=[a for a in shared if f[a]!=g[a]]
        if len(same)>=2 and different:
            a=different[0]
            return dict(maps=[i,j],agreement_arrows=[[x,f[x]] for x in same],
                        disagreement=[a,f[a],g[a]],
                        proof='Two affine permutations agreeing at two distinct inputs are identical: their affine difference has two roots. The unequal output at the third input contradicts this under every global labelling. This is a shorter post-measurement rendering of the frozen short-word test, not a new selected significance endpoint.')
    return None

def independent_word_counts(hits,saved):
    # Dynamic counting of identical partial actions, rather than the native word DFS.
    generators=[]
    for h in hits:
        generators.append(dict(h['arrows']));generators.append({b:a for a,b in h['arrows']})
    states={tuple((i,i) for i in range(83)):1};visits=[];bad=0;state_sizes=[]
    for depth in range(1,5):
        next_states=collections.Counter()
        for pairs,multiplicity in states.items():
            if len(pairs)<3:continue
            for g in generators:
                action=tuple((a,g[b]) for a,b in pairs if b in g)
                next_states[action]+=multiplicity
        states=next_states;visits.append(sum(states.values()));state_sizes.append(len(states))
        for pairs,multiplicity in states.items():
            if sum(a==b for a,b in pairs)>=2 and any(a!=b for a,b in pairs):bad+=multiplicity
    comm=0
    for a,b in itertools.product(range(len(generators)),repeat=2):
        image={x:x for x in range(83)}
        for j in [a,b,a^1,b^1]:
            image={x:generators[j][y] for x,y in image.items() if y in generators[j]}
        comm+=any(x==y for x,y in image.items()) and any(x!=y for x,y in image.items())
    assert visits==saved['words_visited_by_length']
    assert bad==saved['two_fixed_moved_words']
    assert comm==saved['fixed_moved_commutators']
    return dict(words_visited_by_length=visits,two_fixed_moved_words=bad,
                fixed_moved_commutators=comm,distinct_partial_actions_by_depth=state_sizes)

def main():
    clock('closeout_independent_recount_start')
    inputs=read(R/'MAPS1058.json');measure=read(R/'INVARIANTS1058.json')
    rows=[dict(name='eye_raw',**recount(inputs,measure['raw']))]
    if measure['merged']:
        rows.append(dict(name='eye_merged',**recount(measure['merged_passages'],measure['merged'])))
    certificates=[]
    for name,hits,w in [('raw',inputs,measure['words']),('merged',measure['merged_passages'],measure['merged_words'])]:
        if w:
            for kind in ['ordinary_certificate','commutator_certificate']:
                z=certify(hits,w[kind],kind.startswith('commutator'))
                if z:certificates.append(dict(name=name,kind=kind,**z))
    nulls=read(R/'NULL_SCREEN1058.json')['nulls']
    for i,z in enumerate(nulls):
        cert=read(R/f'NULL_CERT_{i}_1058.json');p=cert['permutation']
        transformed=[dict(h,arrows=sorted([[p[a],p[b]] for a,b in h['arrows']])) for h in inputs]
        rows.append(dict(name=f'null_{i}_raw',**recount(transformed,z['raw'])))
        if z['merged']:
            rows.append(dict(name=f'null_{i}_merged',**recount(z['merged_passages'],z['merged'])))
    # Recount zero doubles from the retained Stage1 packet, never the original source path.
    cached=read(G/'inputs/eye_structure_packet.json')['ciphertext']
    double_positions=[(i,j) for i,row in enumerate(cached) for j in range(1,len(row)) if row[j-1]==row[j]]
    assert len(double_positions)==measure['packet_facts']['adjacent_doubles']
    assert len(set(x for row in cached for x in row))==measure['packet_facts']['labels']
    assert list(map(len,cached))==measure['packet_facts']['lengths']
    for i in range(4):
        child=read(G/'inputs'/f'null_{i}.json')['ciphertext'];cert=read(R/f'NULL_CERT_{i}_1058.json');p=cert['permutation']
        assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(cached,child))
        assert not any(a==b for row in child for a,b in zip(row,row[1:]))
        for h in inputs:
            assert all(child[h['i']][h['s']+t]==p[cached[h['i']][h['s']+t]] and child[h['j']][h['u']+t]==p[cached[h['j']][h['u']+t]] for t in range(h['n']))
    geometry=merged_geometry(inputs)
    assert geometry['windows']==len(measure['merged_passages'])==12
    historical=read(ROOT/'results/near_copy_source_20261031/EYE_RECOUNT.json')
    assert geometry['closures']['total']==historical['closures_m']['total']==7
    assert len(geometry['inconsistent_unions'])==len(measure['merged_conflicts'])==3
    word_counts=independent_word_counts(inputs,measure['words'])
    for z in nulls:
        for field in ['words_visited_by_length','two_fixed_moved_words','fixed_moved_commutators']:
            assert z['words'][field]==word_counts[field]
    write(R/'RECOUNT1058.json',dict(status='PASS',implementation=pin(Path(__file__)),rows=rows,
        obstruction_certificates=certificates,adjacent_doubles=len(double_positions),labels=83,
        merged_coordinate_geometry=geometry,affine_pair_witness=affine_pair_witness(inputs),
        independently_counted_words=word_counts,null_word_counts_equal_by_certified_common_conjugation=True,
        recovery_witnesses_emitted=0,reencrypted_recovery_witnesses=0,eye_source_reopened=False,
        scope='Independent graph BFS, weak-component path classification, all-root orientation-deduplicated interval cycles, scalar map compositions, and label-by-label proof-certificate replay. No call/import of the primary invariant functions. Cached Stage1 projection only.'))
    clock('closeout_independent_recount_complete',rows=len(rows),certificates=len(certificates))
if __name__=='__main__':main()
