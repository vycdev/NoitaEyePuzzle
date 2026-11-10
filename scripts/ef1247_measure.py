"""Partial-permutation measurements; no puzzle decoder or unknown-key search."""
from ef1247_common import *

POLICIES={
 'core1071':dict(margin=4,min_length=24,conflict='longest'),
 'shortcore':dict(margin=4,min_length=16,conflict='longest'),
 'dropconflict':dict(margin=4,min_length=16,conflict='drop'),
 'trim6':dict(margin=6,min_length=16,conflict='longest'),
 'release1231':dict(margin=4,min_length=16,conflict='longest',release=True),
 'raw':dict(margin=0,min_length=1,conflict='none'),
}
def extract(ct,windows,policy='core1071'):
    rule=POLICIES[policy];out=[];dropped=[]
    for w in windows:
        if rule.get('release') and w['id'] in (10,11):
            dropped.append([w['id'],'whole_10_11']);continue
        m=rule['margin'];positions=[k for k in range(m,w['n']-m) if not(rule.get('release') and (w['j'],w['t']+k) in {(7,97),(8,95)})]
        if len(positions)<rule['min_length']:
            dropped.append([w['id'],'short']);continue
        pairs=[(ct[w['i']][w['s']+k],ct[w['j']][w['t']+k]) for k in positions]
        xs=collections.defaultdict(set);ys=collections.defaultdict(set)
        for x,y in pairs:xs[x].add(y);ys[y].add(x)
        # Keep every unambiguous observed arrow; never overwrite a conflict.
        f={x:next(iter(v)) for x,v in xs.items() if len(v)==1 and len(ys[next(iter(v))])==1}
        good=[k for k,(x,y) in zip(positions,pairs) if f.get(x)==y]
        out.append(dict(w,positions=good,observed_positions=len(positions),bad_positions=len(positions)-len(good),f=f,arrows=sorted(map(list,f.items()))))
    bad=[]
    for a,b in itertools.combinations(out,2):
        if (a['i'],a['j'],a['t']-a['s'])!=(b['i'],b['j'],b['t']-b['s']):continue
        pa={a['s']+k for k in a['positions']};pb={b['s']+k for k in b['positions']}
        if not pa&pb:continue
        f=a['f'];g=b['f'];pairs=list(f.items())+list(g.items());h=dict(pairs)
        if len(set(h.values()))!=len(h) or any(h[x]!=y for x,y in pairs):bad.append((a['id'],b['id']))
    ban=set()
    if rule['conflict']!='none':
        adj=collections.defaultdict(set)
        for a,b in bad:adj[a].add(b);adj[b].add(a)
        seen=set()
        for a in sorted(adj):
            if a in seen:continue
            todo=[a];seen.add(a)
            for b in todo:
                for c in sorted(adj[b]-seen):seen.add(c);todo.append(c)
            ban.update(todo)
            if rule['conflict']=='longest':
                best=min((w for w in out if w['id'] in todo),key=lambda w:(-len(w['positions']),-(len(w['positions'])-len(w['f'])),w['i'],w['j'],w['s'],w['t'],w['id']))
                ban.remove(best['id'])
    for i in sorted(ban):dropped.append([i,'overlap_conflict'])
    return [w for w in out if w['id'] not in ban],dict(dropped=dropped,conflict_edges=bad,conflict_policy=rule)

def shape(f):
    assert len(set(f.values()))==len(f)
    vertices=set(f)|set(f.values());seen=set();chains=[];cycles=[]
    for start in sorted(set(f)-set(f.values())):
        path=[start];seen.add(start)
        while path[-1] in f:path.append(f[path[-1]]);seen.add(path[-1])
        chains.append(path)
    for start in sorted(vertices-seen):
        if start in seen:continue
        path=[];x=start
        while x not in seen:seen.add(x);path.append(x);x=f[x]
        assert x==start;cycles.append(path)
    lens=[len(c) for c in cycles];nontriv=[n for n in lens if n>1]
    order=math.lcm(*lens) if lens else 1
    # Every nonfixed incident vertex must move, even at an open chain's tail.
    moved={x for x,y in f.items() if x!=y}|{y for x,y in f.items() if x!=y}
    return dict(arrows=len(f),fixed=sum(x==y for x,y in f.items()),cycles=cycles,cycle_lengths=sorted(lens),chain_lengths=sorted(len(p)-1 for p in chains),chains=chains,order_divisor=order,moved_lower=len(moved),nontrivial_cycle_lengths=sorted(nontriv),unequal_closed_lengths=len(set(nontriv))>1)

def compose(f,g):
    """f o g on its certified common domain."""
    return {x:f[y] for x,y in g.items() if y in f}
def invert(f):return {v:k for k,v in f.items()}

def measure(ct,windows,policy='core1071'):
    maps,meta=extract(ct,windows,policy);shapes=[shape(w['f']) for w in maps]
    defined=failed=0;squares=[]
    for a,b in itertools.combinations(maps,2):
        fg=compose(a['f'],b['f']);gf=compose(b['f'],a['f'])
        for x in sorted(set(fg)&set(gf)):
            defined+=1;failed+=fg[x]!=gf[x]
            squares.append([a['id'],b['id'],x,fg[x],gf[x]])
    d=DSU(N)
    for w in maps:
        for x,y in w['f'].items():d.union(x,y)
    groups=collections.defaultdict(list)
    for i in range(N):groups[d.find(i)].append(i)
    components=sorted(groups.values(),key=lambda x:(-len(x),x))
    # Charts at aligned copy cells: products only telescope if the middle
    # entrance is literally the same body AND physical clock.
    edge={};tri=[];composites=[]
    for w in maps:
        a=(w['i'],w['s']);b=(w['j'],w['t'])
        edge.setdefault((a,b),[]).append((w['id'],w['f']))
        edge.setdefault((b,a),[]).append((w['id'],invert(w['f'])))
    # Use the common intersected entrance when a third copy is aligned inside
    # a window. The full map is constant throughout a genuine copied span.
    for a,b in itertools.combinations(maps,2):
        for rev_a in (False,True):
            ai,as0,aj,at=(a['j'],a['t'],a['i'],a['s']) if rev_a else (a['i'],a['s'],a['j'],a['t'])
            af=invert(a['f']) if rev_a else a['f']
            for rev_b in (False,True):
                bi,bs,bj,bt=(b['j'],b['t'],b['i'],b['s']) if rev_b else (b['i'],b['s'],b['j'],b['t'])
                if aj!=bi:continue
                lo=max(at+min(a['positions'],default=a['n']),bs+min(b['positions'],default=b['n']))
                hi=min(at+max(a['positions'],default=-1)+1,bs+max(b['positions'],default=-1)+1)
                if lo>=hi:continue
                # A shared physical middle clock alone is insufficient when
                # endpoints use different prefix offsets. Rebase entrances.
                left_s=as0+lo-at;right_s=bt+lo-bs
                comp=compose(invert(b['f']) if rev_b else b['f'],af)
                compshape=shape(comp)
                composites.append(dict(a=a['id'],b=b['id'],left=[ai,left_s],right=[bj,right_s],shape=compshape))
                for c in maps:
                    if c['id'] in (a['id'],b['id']):continue
                    for rev_c in (False,True):
                        ci,cs,cj,ct0=(c['j'],c['t'],c['i'],c['s']) if rev_c else (c['i'],c['s'],c['j'],c['t'])
                        if (ci,cj,ct0-cs)!=(ai,bj,right_s-left_s):continue
                        # Require an actual common coordinate interval.
                        if max(left_s,cs+min(c['positions'],default=c['n']))>=min(left_s+hi-lo,cs+max(c['positions'],default=-1)+1):continue
                        cf=invert(c['f']) if rev_c else c['f']
                        for x in sorted(set(comp)&set(cf)):
                            tri.append([a['id'],b['id'],c['id'],x,comp[x],cf[x]])
    # Avoid treating ordered/reversed duplicate triangle paths as independent.
    tri_unique={tuple(z) for z in tri}
    hist=collections.Counter(c for s in shapes for c in s['cycle_lengths'])
    arrows=sum(s['arrows'] for s in shapes);fixed=sum(s['fixed'] for s in shapes)
    gaprows=[]
    for w,s in zip(maps,shapes):
        gaprows.append(dict(id=w['id'],clock_offset=w['t']-w['s'],fixed=s['fixed'],arrows=s['arrows'],same_body=w['i']==w['j']))
    # Cross-body clock offset is NOT the length of an intervening action word.
    metrics=dict(maps=len(maps),arrows=arrows,fixed=fixed,fixed_rate=fixed/arrows if arrows else None,
      closed_cycles=sum(len(s['cycles']) for s in shapes),nontrivial_cycles=sum(len(s['nontrivial_cycle_lengths']) for s in shapes),
      open_chains=sum(len(s['chains']) for s in shapes),max_closed_cycle=max(hist,default=0),
      max_chain=max((c for s in shapes for c in s['chain_lengths']),default=0),
      unequal_cycle_maps=sum(s['unequal_closed_lengths'] for s in shapes),
      max_order_divisor=max((s['order_divisor'] for s in shapes),default=1),
      comm_defined=defined,comm_failed=failed,comm_rate=failed/defined if defined else None,
      comm_signed=2*failed-defined,largest_component=len(components[0]),components=len(components),
      union_vertices=len(set(x for w in maps for pair in w['f'].items() for x in pair)),
      triangle_defined=len(tri_unique),triangle_failed=sum(z[-1]!=z[-2] for z in tri_unique),
      max_moved_lower=max((s['moved_lower'] for s in shapes),default=0),
      affine_forbidden_cycles=sum(c not in (1,2,41,82,83) for s in shapes for c in s['cycle_lengths']),
      cyclic83_obstructions=sum(any(c>1 and c!=83 for c in s['cycle_lengths']) or (s['fixed']>0 and s['moved_lower']>0) for s in shapes),
      bad_positions=sum(w['bad_positions'] for w in maps))
    flat=collections.Counter(sum(ct,[]));total=sum(LENGTHS)
    metrics.update(labels=len(flat),doubles=sum(x==y for a in ct for x,y in zip(a,a[1:])),histogram_chi2=sum((flat[x]-total/N)**2/(total/N) for x in range(N)))
    return dict(metrics=metrics,maps=[dict(id=w['id'],i=w['i'],s=w['s'],j=w['j'],t=w['t'],n=w['n'],positions=w['positions'],arrows=w['arrows'],shape=s) for w,s in zip(maps,shapes)],extraction=meta,components=components,commutation_witnesses=squares,triangles=sorted(map(list,tri_unique)),composites=composites,gap_fixed=gaprows)
