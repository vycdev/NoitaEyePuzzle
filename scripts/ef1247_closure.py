"""Necessary copy-chart closure, without any unknown-key or plaintext fit."""
from ef1247_run import *

def closure(maps):
    # A chart variable (state,glyph) denotes the card site holding that glyph.
    # M(x)=y at aligned states s,t forces chart[s,x]=chart[t,y]. Charts are
    # permutations, so two glyphs in one row cannot become the same variable.
    index={};nodes=[];links=[]
    def node(v):
        if v not in index:index[v]=len(nodes);nodes.append(v)
        return index[v]
    def tie(a,b,label):links.append((node(a),node(b),label))
    for b in range(1,9):
        for x in range(N):tie((0,0,x),(b,0,x),[-1,b])
    for w in maps:
        f=dict(w['arrows'])
        ks=sorted(set(w['positions'])|{k+1 for k in w['positions']})
        for k in ks:
            for x,y in f.items():tie((w['i'],w['s']+k,x),(w['j'],w['t']+k,y),[w['id'],k,x,y])
    d=DSU(len(nodes))
    for a,b,_ in links:d.union(a,b)
    byrow={};collisions=[]
    for n,(body,clock,glyph) in enumerate(nodes):
        key=(body,clock,d.find(n))
        if key in byrow and nodes[byrow[key]][2]!=glyph:collisions.append((byrow[key],n))
        else:byrow[key]=n
    witness=None
    if collisions:
        a,b=collisions[0];adj=collections.defaultdict(list)
        for u,v,label in links:adj[u].append((v,label));adj[v].append((u,label))
        todo=collections.deque([a]);parents={a:None}
        while todo and b not in parents:
            u=todo.popleft()
            for v,label in adj[u]:
                if v not in parents:parents[v]=(u,label);todo.append(v)
        path=[];x=b
        while x!=a:
            y,label=parents[x];path.append(dict(left=nodes[y],right=nodes[x],edge=label));x=y
        path.reverse();witness=dict(row=nodes[a][:2],glyphs=[nodes[a][2],nodes[b][2]],path=path)
    return dict(row_collisions=len(collisions),necessary_closure_survives=not collisions,first_witness=witness,
                maps=[w['id'] for w in maps],lifted_equalities=len(links))

def run():
    checkpoint('continuation_closure_before')
    ct=eye();result={};subsets={}
    for sel,windows in geometry().items():
        result[sel]={}
        for policy in POLICIES:
            maps,_=extract(ct,windows,policy)
            result[sel][policy]=closure(maps)
        maps,_=extract(ct,windows,'core1071');rows=[]
        for k in range(len(maps)+1):
            for chosen in itertools.combinations(maps,k):
                z=closure(chosen);d=DSU(N)
                for w in chosen:
                    for x,y in w['f'].items():d.union(x,y)
                size=max(collections.Counter(d.find(x) for x in range(N)).values())
                z.update(largest_component=size,support_lower=1+math.ceil((size-1)/27) if size>1 else 0)
                rows.append(z)
        best=max(len(z['maps']) for z in rows if z['necessary_closure_survives'])
        subsets[sel]=dict(all_subsets=rows,maximum_maps_surviving=best,
             maximum_subsets=[z for z in rows if z['necessary_closure_survives'] and len(z['maps'])==best])
    controls=[]
    for sel,windows in geometry().items():
        for noise in (0,2):
            rr=[]
            for i in range(50):
                seed=SEED_SHIFT+1247400000+100000*(sel=='D1242')+10000*noise+i
                rng=random.Random(seed);text,_=source(windows,rng,noise,sel);deck,actions=key('C0',rng);packet,_=encode(text,deck,actions)
                maps,_=extract(packet,windows,'core1071');z=closure(maps)
                if noise==0:assert z['necessary_closure_survives']
                rr.append(z['row_collisions'])
            controls.append(dict(selection=sel,noise=noise,C0_n=50,seed_scope='first50 unchanged main C0 packets replayed, not 50 additional keys',row_collision_counts=rr,packets_with_collision=sum(x>0 for x in rr),central95=np.quantile(rr,[.025,.975],method='inverted_cdf').tolist()))
    dump('COPY_CHART_CLOSURE',dict(equation='chart[source_state,x] = chart[target_state,M(x)] for every supported map arrow and aligned before/after-letter state; common reset charts are equal; row injectivity is necessary.',
       warning='Necessary closure survival is not a complete legal key or a source-copy proof. A collision certifies the conjunction of copy premises impossible under the family.',eye=result,primary_subsets=subsets,matched_C0=controls))
    checkpoint('continuation_closure_complete')

if __name__=='__main__':run()
