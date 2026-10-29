import itertools, random, json, copy, hashlib, time
import finite210 as f
import run210 as r
n,ms=r.fixture(); perms=list(itertools.permutations(range(n)))
# Independently enumerate physical powers and all h,g, not the graph's feasibility predicate.
def brute(h,g,k,x):
    inv=[g.index(y) for y in range(n)]
    for _ in range(abs(k)): x=(g if k>=0 else inv)[x]
    return h[x]
witnesses=[]
for h in perms:
    for g in perms:
        if all(brute(h,g,f.K[i],x)==y for i,m in enumerate(ms) for x,y in m.items()): witnesses.append([h,g])
assert not witnesses and not f.old.engine(ms)['certificate']
z=f.checked(ms,n); assert z['general_reject']
# A single relation and its inverse have no nonzero closed-walk discrepancy.
zero=[{0:0},{1:0},{2:1},{3:2}]; z0=f.checked(zero,4); c=next(c for c in z0['components'] if set(c['potentials'])=={0,1}); assert c['potentials'][1]==-6 and 4 in c['admissible'] and 3 not in c['admissible']
# Independent cycles may occupy the same underlying orbit: do not add component minima.
shared=f.plant(list(range(4)),[1,2,3,0],[{0},{1},{2},{3}]); assert not f.checked(shared,4)['general_reject']
# Find an explicit output comparison violation, including output-label collision cases.
rng=random.Random(210001000); found=None
for trial in range(20000):
    size=5; maps=[]
    for _ in range(4):
        count=rng.randrange(1,6); maps.append(dict(zip(rng.sample(range(size),count),rng.sample(range(size),count))))
    zz=f.checked(maps,size)
    for component in zz['components']:
        for d,w in component['eliminations'].items():
            if w['kind']=='outputs': found={'maps':maps,'d':d,'witness':w,'full':zz}; break
        if found: break
    if found: break
assert found
# Actual exporter/finalizer outputs are written and reread for all control branches.
rows={}
for status,obj,opts in [('REFUTED',z,{}),('UNRESOLVED',z0,{}),('MISMATCH',z0,{'mismatch':True}),('STOP',z0,{'gate':False})]:
    val=r.finish(obj,**opts); assert val==status; f.save('generated/rehearsal_'+status+'.json',{'status':val,'certificate':obj}); assert json.loads((f.R/'generated'/('rehearsal_'+status+'.json')).read_text())['status']==status; rows[status]=val
# Mutate paths and both witness types, checking direct checker rejects each.
for which in ('witness','path'):
    x=copy.deepcopy(z); comp=next(c for c in x['components'] if not c['admissible'])
    if which=='witness': comp['eliminations']['1']={'kind':'sites','x':1,'y':1}
    else: comp['paths'][2][0][1]*=-1
    try: f.verify(ms,n,x); raise RuntimeError('accepted mutation')
    except AssertionError: pass
f.save('SUPPLEMENT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'strict_fixture_hg_exhausted':len(perms)**2,'feasible_count':len(witnesses),'baseline_unresolved':True,'zero_loop_periodic_potentials':c,'same_cycle_different_components':'pass','output_witness':found,'rehearsal_export_branches':rows,'mutated_witness_and_path':'rejected'})
