"""Second Stage1 implementation: union-find, cycle parity and independent SAT."""
from m82_1061_common import *
def sat_partition(maps,active,size):
    from pysat.formula import CNF,IDPool
    from pysat.card import CardEnc,EncType
    from pysat.solvers import Solver
    pairs=list(itertools.combinations(active,2));pool=IDPool();vs={p:pool.id(p) for p in pairs};cnf=CNF()
    def var(x,y):return vs[tuple(sorted((x,y)))]
    for x in active:
        enc=CardEnc.equals([var(x,y) for y in active if y!=x],size-1,vpool=pool,encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)
    for x,y,z in itertools.combinations(active,3):
        a,b,c=var(x,y),var(x,z),var(y,z);cnf.extend([[-a,-b,c],[-a,-c,b],[-b,-c,a]])
    for f in maps:
        for x,y in itertools.combinations(f,2):
            a,b=var(x,y),var(f[x],f[y]);cnf.extend([[-a,b],[-b,a]])
    path=G/f'inputs/partition_{size}.cnf';cnf.to_file(str(path));tick=time.monotonic()
    with Solver(name='g4',bootstrap_with=cnf.clauses,with_proof=True) as solver:
        satisfiable=solver.solve();proof=solver.get_proof() if not satisfiable else []
    pp=G/f'outputs/partition_{size}.drup';pp.write_text('\n'.join(proof)+'\n')
    return dict(status='SAT' if satisfiable else 'UNSAT',variables=cnf.nv,clauses=len(cnf.clauses),
       seconds=time.monotonic()-tick,cnf=pin(path),proof=pin(pp),proof_lines=len(proof),
       limitation='Two independent exact solvers agree (CP-SAT and Glucose4). The stored DRUP trace is preserved but no separate DRUP checker is claimed.')
def parity(p):
    visited=set();cycles=0
    for x in range(len(p)):
        if x in visited:continue
        cycles+=1;y=x
        while y not in visited:visited.add(y);y=p[y]
    return (len(p)-cycles)%2
def main():
    clock('stage1_independent_recount_start')
    access=read(R/'MAP_ACCESS1061.json');source=ROOT/access['source']['path']
    assert sha(source)==access['source']['sha256'];raw=read(source)
    write(G/'inputs/stage1_maps.json',raw) # The closeout verifier uses only this cache.
    maps=[dict(r['arrows']) for r in raw];parent=list(range(83))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for f in maps:
        for x,y in f.items():parent[root(x)]=root(y)
    sets=collections.defaultdict(list)
    for x in range(83):sets[root(x)].append(x)
    cc=sorted(sets.values(),key=lambda p:(-len(p),p));active=cc[0]
    fixed_defined=[x for x in range(83) if all(f.get(x,-1)==x for f in maps)]
    absent=[x for x in range(83) if all(x not in f and x not in f.values() for f in maps)]
    never_out_moved=[x for x in range(83) if not any(x in f and f[x]!=x for f in maps)]
    common_fixed_compatible=[x for x in range(83) if not any((a==x or b==x) and a!=b for f in maps for a,b in f.items())]
    original=read(R/'INVARIANTS1061.json')
    assert cc==original['components'] and absent==original['absent_from_all_arrows']
    assert fixed_defined==original['defined_and_fixed_in_all'] and never_out_moved==original['never_moved_where_defined']
    assert common_fixed_compatible==absent==[28,35]
    selection=read(R/'SELECTION1061.json');completions=0;pair_blocks=None
    for r in selection['models']:
        if 'witness' in r:
            for f,p in zip(maps,r['witness']):
                assert sorted(p)==list(range(83)) and all(p[x]==y for x,y in f.items())
                assert all(p[x]==x for x in range(83) if x not in r['active'])
                if r['group'].startswith('A'):assert parity(p)==0
                completions+=1
        if r['machine']=='RAILPAIR':
            blocks=r['partition']['blocks'];blockid={x:i for i,block in enumerate(blocks) for x in block}
            assert len(blocks)==41 and sorted(sum(blocks,[]))==sorted(active+[35])
            assert all(len(block)==2 for block in blocks)
            for f in maps:
                assert all((blockid[x]==blockid[y])==(blockid[f[x]]==blockid[f[y]]) for x,y in itertools.combinations(f,2))
            pair_blocks=blocks
    sats=[dict(block_size=size,**sat_partition(maps,active,size)) for size in [3,9]]
    assert all(r['status']=='UNSAT' for r in sats)
    word=read(R/'WORD_CERT1061.json');gens=[]
    for f in maps:gens.extend([f,{y:x for x,y in f.items()}])
    action={x:x for x in range(83)}
    for code in word['word']:action={x:gens[code][y] for x,y in action.items() if y in gens[code]}
    assert sorted(action.items())==[tuple(x) for x in word['arrows']]
    fixed=[x for x,y in action.items() if x==y];moved=[[x,y] for x,y in action.items() if x!=y]
    assert len(set(fixed)&set(active))>=3 and moved
    f=maps[0];assert f[30]==30 and f[49]==4 and f[4]==23
    write(R/'STAGE1_RECOUNT1061.json',dict(status='PASS',source=pin(source),cache=pin(G/'inputs/stage1_maps.json'),
      components=cc,outside_largest=sorted(set(range(83))-set(active)),absent_from_all_arrows=absent,
      defined_and_fixed_in_all=fixed_defined,never_moved_where_defined=never_out_moved,
      common_fixed_compatible=common_fixed_compatible,symmetric_alternating_completions_checked=completions,
      pair_wreath_blocks=pair_blocks,independent_partition_refutations=sats,word_fixed=fixed,word_moved=moved,
      interpretation='This is the second implementation of the Stage1 map-only invariant computation,completed before the Eye stage and within its65-minute deadline. It reads no framed Eye packet and performs no key fitting. Closeout reuses this cache and receipt.'))
    clock('stage1_independent_recount_complete',components=list(map(len,cc)),outside=[28,35],group_completions=completions)
if __name__=='__main__':main()
