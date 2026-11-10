from ms1269_common import *
import gzip, statistics

def tiny():
    clock('stage1_finite_support_before');bounds={}
    # Every partial bijection on six cards occurs as a restriction of a full
    # permutation. Independently enumerate its minimum completion support.
    for p in itertools.permutations(range(6)):
        support=sum(x!=y for x,y in enumerate(p))
        for bits in range(64):
            a=tuple((x,p[x]) for x in range(6) if bits>>x&1)
            bounds[a]=min(bounds.get(a,6),support)
    def topology(a):
        f=dict(a);adj=collections.defaultdict(set);incoming=collections.Counter(f.values())
        for x,y in a:adj[x].add(y);adj[y].add(x)
        todo=set(adj);closed=[];chains=[]
        while todo:
            root=todo.pop();cc={root};stack=[root]
            while stack:
                x=stack.pop()
                for y in adj[x]:
                    if y not in cc:cc.add(y);todo.discard(y);stack.append(y)
            if all(x in f and incoming[x]==1 for x in cc):closed.append(len(cc))
            else:chains.append(len(cc)-1)
        return sorted(closed),sorted(chains)
    for a,s in bounds.items():
        got=shape(a);assert got['support_floor']==s
        assert topology(a)==(got['closed_cycles'],got['open_chains'])
    a=tuple((x,x+1) for x in range(6));assert topology(a)==([], [6])
    assert shape(a)['support_floor']==shape(a)['cycle_length_floor']==7
    dump('FINITE_SUPPORT',dict(cards=6,full_permutations=720,partial_bijections=len(bounds),all_exact_minimum_supports_match=True,independent_undirected_component_shapes_match=True,seven_vertex_chain_boundary_passes=True))
    clock('stage1_finite_support_complete',partials=len(bounds))

def supplement():
    clock('stage1_shape_ranges_before');bytag=collections.defaultdict(list);allactive=collections.defaultdict(list);geos=collections.defaultdict(lambda:collections.defaultdict(list));witnesses=[]
    with gzip.open(G/'branch_censuses.jsonl.gz','rt') as f:
        for line in f:
            x=json.loads(line);rr=x['runs'];tag=x['tag'];closed=collections.Counter(v for r in rr for v in r['closed_cycles']);chains=collections.Counter(v for r in rr for v in r['open_chains'])
            bytag[tag].append(dict(closed=closed,chains=chains))
            allactive[tag].extend(r for r in rr if r['product_length'])
            for r in rr:geos[tag][tuple(r[k] for k in ('i','s','j','t','n'))].append(r)
    layouts=[]
    for tag,rows in bytag.items():
        dist={}
        for kind in ('closed','chains'):
            lengths=sorted({k for r in rows for k in r[kind]})
            dist[kind]={str(k):dict(min=min(r[kind][k] for r in rows),median=statistics.median(r[kind][k] for r in rows),max=max(r[kind][k] for r in rows)) for k in lengths}
        cc=contract()[tag];sel=census(cc['full_closure_runs'],source_dsu(cc['original_windows'],cc['background'],cc['best_edit_cells']));best=max(r['average_touch_floor'] for r in sel)
        witnesses.append(dict(tag=tag,selected_max_average=best,runs=[r for r in sel if r['average_touch_floor']==best],selected_max_support_runs=[r for r in sel if r['support_floor']==max(q['support_floor'] for q in sel)]))
        active=allactive[tag]
        layouts.append(dict(tag=tag,cycle_chain_histogram_ranges=dist,active_run_ranges={k:dict(min=min(r[k] for r in active),median=statistics.median(r[k] for r in active),max=max(r[k] for r in active)) for k in ('defined_arrows','fixed_points','support_floor','product_length','average_touch_floor','rank_floor','cycle_length_floor')}))
        # Complete per-geometry scalar and length-multiplicity ranges. The
        # substantial matrix is kept as regenerable bulk, not a large receipt.
        per=[]
        for geo,rr in sorted(geos[tag].items()):
            o=dict(geometry=geo,present=len(rr),statistics={})
            for k in ('defined_arrows','fixed_points','support_floor','product_length','average_touch_floor','rank_floor','cycle_length_floor'):
                vals=[r[k] for r in rr];o['statistics'][k]=[min(vals),statistics.median(vals),max(vals)]
            for kind in ('closed_cycles','open_chains'):
                lens=sorted({v for r in rr for v in r[kind]});o[kind]={str(v):[min(r[kind].count(v) for r in rr),statistics.median(r[kind].count(v) for r in rr),max(r[kind].count(v) for r in rr)] for v in lens}
            per.append(o)
        write(G/f'FULL_PER_RUN_RANGES_{tag}.json',per)
    dump('SHAPE_RANGES',dict(layouts=layouts));dump('BOUND_WITNESSES',dict(layouts=witnesses));clock('stage1_shape_ranges_complete')
if __name__=='__main__':tiny();supplement()
