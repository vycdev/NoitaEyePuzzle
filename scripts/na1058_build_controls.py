"""Build owned native helpers and validate invariant rejection on known group maps."""
from na1058_invariants import *
import shutil
def run_case(n,maps,name):
    p=G/'inputs'/f'control_{name}.txt'
    with p.open('w') as f:
        f.write(f'{n} {len(maps)}\n')
        for row in maps:f.write(' '.join(map(str,row))+'\n')
    p0=time.monotonic()
    out=json.loads(subprocess.check_output([str(G/'words'),str(p)],text=True))
    write(G/'outputs'/f'control_{name}.json',out)
    return dict(name=name,n=n,maps=len(maps),ordinary=out['two_fixed_moved_words'],
                commutators=out['fixed_moved_commutators'],seconds=time.monotonic()-p0,
                input=pin(p),output=pin(G/'outputs'/f'control_{name}.json'))
def main():
    clock('stage1_build_controls_start')
    assert read(R/'RESERVATIONS1058.json')['plants_generated']==0
    builds=[]
    for source,dest in [('scripts/m61_core751.cpp','core751.cpp'),('scripts/cl1030_null_kernel.cpp','null759.cpp')]:
        shutil.copyfile(ROOT/source,G/dest);assert sha(ROOT/source)==sha(G/dest)
    for args in [
        ['clang++','-O3','-std=c++17','-dynamiclib',str(G/'core751.cpp'),'-o',str(G/'core.dylib')],
        ['clang++','-O3','-std=c++17','-dynamiclib',str(G/'null759.cpp'),'-o',str(G/'null.dylib')],
        ['clang++','-O3','-std=c++17',str(ROOT/'scripts/na1058_words.cpp'),'-o',str(G/'words')]]:
        t=time.monotonic();subprocess.run(args,check=True,timeout=60)
        builds.append(dict(command=args,seconds=time.monotonic()-t,binary=pin(args[-1])))
    rng=random.Random(1058000000);rows=[]
    for n in [5,7,11,83]:
        for case in range(4):
            labeling=list(range(n));rng.shuffle(labeling)
            maps=[]
            for j in range(4):
                m=rng.randrange(1,n);b=rng.randrange(n);full={labeling[x]:labeling[(m*x+b)%n] for x in range(n)}
                domain=set(rng.sample(range(n),max(3,n-2)))
                maps.append([full[x] if x in domain else -1 for x in range(n)])
            z=run_case(n,maps,f'affine_{n}_{case}');assert z['ordinary']==z['commutators']==0,z
            rows.append(z)
    bad=run_case(5,[[0,1,3,-1,-1]],'two_fixed_and_moved')
    assert bad['ordinary']>0
    s=list(range(5));s[0],s[1]=s[1],s[0]
    t=list(range(5));t[1],t[2]=t[2],t[1]
    c=run_case(5,[s,t],'nontranslation_commutator');assert c['commutators']>0
    # The real group predicate must reject a reflection fixture with a spurious length2 path.
    lawful=map_stats([(0,0),(1,2),(2,1),(3,4),(4,3)])
    mutant=map_stats([(0,0),(1,2),(2,3)])
    assert not any(len(p)>2 for p in lawful['open_paths'])
    assert any(len(p)>2 for p in mutant['open_paths'])
    write(R/'INVARIANT_CONTROLS1058.json',dict(status='PASS',builds=builds,
        legal_affine_cases=rows,false_refutations=0,reduced_sets=12,full_degree83_sets=4,
        sensitive_negative_controls=[bad,c,dict(name='broken_reflection',caught=True)],
        sensitive_controls_caught=3,scope='Group-invariant controls only, not a recovery solver, pilot or owner gate.',
        seeds='1058000000',source=pin(Path(__file__))))
    clock('stage1_build_controls_complete',affine_positives=16,caught_negatives=3)
if __name__=='__main__':main()
