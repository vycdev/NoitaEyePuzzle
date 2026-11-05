"""Frozen exact raw-map group completion predicates; no puzzle input at import."""
from m82_1061_models import *
def components(maps):
    adj={i:set() for i in range(83)}
    for f in maps:
        for a,b in f.items():adj[a].add(b);adj[b].add(a)
    out=[];seen=set()
    for i in range(83):
        if i in seen:continue
        todo=[i];seen.add(i);part=[]
        while todo:
            a=todo.pop();part.append(a)
            for b in adj[a]-seen:seen.add(b);todo.append(b)
        out.append(sorted(part))
    return sorted(out,key=lambda p:(-len(p),p))
def word_action(maps,word):
    gens=[]
    for f in maps:gens.extend([f,{b:a for a,b in f.items()}])
    result={}
    for root in range(83):
        x=root
        for code in word:
            if x not in gens[code]:break
            x=gens[code][x]
        else:result[root]=x
    return result
def complete_symmetric(f,active,even=False):
    assert all(a in active and b in active for a,b in f.items())
    left=sorted(set(active)-f.keys());right=sorted(set(active)-set(f.values()))
    p=dict(f);p.update(zip(left,right))
    if even and permutation_parity([active.index(p[x]) for x in active]):
        assert len(left)>=2;p[left[-2]],p[left[-1]]=p[left[-1]],p[left[-2]]
    return [p.get(x,x) for x in range(83)]
def partition_test(maps,active,b,seconds=120):
    # Equivalence classes of exactly b points, transported in both directions.
    # Each partial block bijection then extends to the complete wreath action.
    from ortools.sat.python import cp_model
    model=cp_model.CpModel();pairs={p:model.new_bool_var('e%d_%d'%p) for p in itertools.combinations(active,2)}
    def edge(a,c):return pairs[tuple(sorted((a,c)))]
    for a in active:model.add(sum(edge(a,c) for c in active if c!=a)==b-1)
    for a,c,d in itertools.combinations(active,3):
        x,y,z=edge(a,c),edge(a,d),edge(c,d)
        model.add_bool_or([x.Not(),y.Not(),z]);model.add_bool_or([x.Not(),z.Not(),y]);model.add_bool_or([y.Not(),z.Not(),x])
    for f in maps:
        for a,c in itertools.combinations(sorted(f),2):model.add(edge(a,c)==edge(f[a],f[c]))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=seconds
    solver.parameters.random_seed=1061000001
    status=solver.solve(model);result=dict(status=solver.status_name(status),seconds=solver.wall_time,num_booleans=len(pairs),block_size=b,active=active)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        blocks=[];seen=set()
        for a in active:
            if a in seen:continue
            block=[a]+[c for c in active if c!=a and solver.value(edge(a,c))];seen.update(block);blocks.append(sorted(block))
        assert sorted(sum(blocks,[]))==active and all(len(x)==b for x in blocks)
        group={x:i for i,block in enumerate(blocks) for x in block}
        assert all((group[a]==group[c])==(group[f[a]]==group[f[c]]) for f in maps for a,c in itertools.combinations(f,2))
        result['blocks']=blocks
    return result
def main():
    clock('stage1_before_map_read')
    freeze=read(R/'SCREEN_FREEZE1061.json')
    for entry in freeze['code']:assert sha(ROOT/entry['path'])==entry['sha256']
    assert not (R/'MAP_ACCESS1061.json').exists(),'Stage1 map computation is single-use'
    write(R/'MAP_ACCESS1061.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet_reads=0))
    source=ROOT/'results/nonabelian_1058_20261105/MAPS1058.json'
    raw=read(source);maps=[dict(h['arrows']) for h in raw]
    cc=components(maps);active=cc[0];outside=sorted(set(range(83))-set(active))
    fixed_or_unseen=[x for x in range(83) if all(x not in f or f[x]==x for f in maps)]
    everywhere_defined_fixed=[x for x in range(83) if all(f.get(x,-1)==x for f in maps)]
    unseen=[x for x in range(83) if all(x not in f and x not in f.values() for f in maps)]
    stats=dict(passages=len(maps),components=cc,outside_largest=outside,
        never_moved_where_defined=fixed_or_unseen,defined_and_fixed_in_all=everywhere_defined_fixed,absent_from_all_arrows=unseen,
        per_map_fixed=[[a for a,b in sorted(f.items()) if a==b] for f in maps])
    write(R/'INVARIANTS1061.json',stats)
    # Fixed prospective word from1058 report. Its arrows are recomputed here.
    word=[0,1,20,27];w=word_action(maps,word)
    cert=dict(word=word,arrows=sorted(w.items()),fixed=[a for a,b in w.items() if a==b],moved=[[a,b] for a,b in w.items() if a!=b])
    write(R/'WORD_CERT1061.json',cert)
    results=[];wreath={}
    for machine in catalogue():
        clock('stage1_before_machine',machine=machine['id'])
        name=machine['id'];group=machine['group'];r=dict(machine=name,group=group,whole_keys=machine['whole_keys'])
        if name in DECKS or name in ['WALL81','WALL82','FOLDA81']:
            even=group.startswith('A');base=list(range(83)) if name in DECKS else active if name!='WALL82' else sorted(active+[outside[-1]])
            completions=[complete_symmetric(f,base,even) for f in maps]
            r.update(status='REALISABLE',witness=completions,reason='Every raw partial bijection has this explicit complete group element; parity adjusted on unused sites where needed.',active=base)
        elif name in ['SD_TRIPLE','RAILPAIR','WALL9']:
            b={'SD_TRIPLE':3,'RAILPAIR':2,'WALL9':9}[name]
            base=active if b!=2 else sorted(active+[outside[-1]])
            p=partition_test(maps,base,b);wreath[name]=p
            r.update(status='SCREEN_OUT' if p['status']=='INFEASIBLE' else 'REALISABLE' if 'blocks' in p else 'UNKNOWN_TIME_LIMIT',
                     reason='Exact common invariant equal-block partition test.',partition=p)
        elif name in ['SD_TRIT','FOLDMOB']:
            bound=1 if name=='SD_TRIT' else 2
            fixed=[x for x in cert['fixed'] if x in active]
            assert len(fixed)>bound and cert['moved']
            r.update(status='SCREEN_OUT',reason=f'A nonidentity group element has at most{bound} fixed active points; the frozen word has{len(fixed)} and moves a point.',certificate=pin(R/'WORD_CERT1061.json'))
        else:
            f=maps[0];fixed=[a for a,b in f.items() if a==b]
            paths=[[a,b,f[b]] for a,b in f.items() if a!=b and b in f and f[b]!=a]
            assert fixed and paths
            r.update(status='SCREEN_OUT',reason='Map0 has a fixed point and a length-two nonreturn path: neither a rotation nor a reflection inD82.',fixed=fixed,path=paths[0])
        results.append(r)
    passers=sorted((r for r in results if r['status']=='REALISABLE'),key=lambda x:(x['whole_keys'],x['machine']))
    kept=[r['machine'] for r in passers[:3]]
    assert all(x in DECKS for x in kept),kept
    write(R/'SELECTION1061.json',dict(status='QUALIFIERS' if kept else 'NO_QUALIFIER',models=results,kept=kept,
        null_interpretation='1058 matched nulls conjugate exactly the same raw maps. Every arbitrary-labelling group-realisation predicate therefore has the identical verdict: a pass can only avoid refutation and supplies no evidence or contrast.',
        scope='All group exclusions quantify all keys and all global labellings, conditional on every raw passage being a genuine equal-context copy. No accidental-isomorph or restarted-copy family is excluded.'))
    write(R/'MAP_ACCESS1061.json',dict(status='COMPLETE',source=pin(source),packet_sha256_inherited=PACKET_SHA,packet_reads=0,map_reads=1,eye_key_fits=0,stage5_runs=0,freeze=pin(R/'SCREEN_FREEZE1061.json')))
    clock('stage1_complete',kept=kept,models=[dict(machine=r['machine'],status=r['status']) for r in results])
    checkpoint('complete raw-map group realisation and select cheapest three')
if __name__=='__main__':main()
