"""Equivalent affine-row merging; original frozen pilot stays preserved.

Two affine permutations agreeing at two glyphs are identical. We may therefore
union their partial arrows (also after reversing one row). This changes neither
the set of possible namings nor the maximum-subset statistic.
"""
from af1282_maximum import *
def merge_rows(maps):
    rows=[dict(arrows=dict(m),origins=[i]) for i,m in enumerate(maps)];proofs=[]
    while True:
        changed=False
        for i,j in itertools.combinations(range(len(rows)),2):
            left=rows[i]['arrows'];right=rows[j]['arrows']
            for reverse in (False,True):
                r={y:x for x,y in right.items()} if reverse else right
                equal=sorted(x for x in left.keys()&r.keys() if left[x]==r[x])
                if len(equal)<2:continue
                origins=sorted(set(rows[i]['origins']+rows[j]['origins']))
                proof=dict(left=sorted(left.items()),right=sorted(r.items()),reversed=reverse,agreements=equal[:2],origins=origins)
                # Equality also requires consistency in the inverse direction.
                pairs=set(left.items())|set(r.items());union=dict(pairs)
                if len(union)!=len(pairs) or len(set(union.values()))!=len(union):
                    proofs.append(proof);return dict(status='UNSAT',core=origins,proofs=proofs)
                proofs.append(proof);rows[i]=dict(arrows=union,origins=origins);rows.pop(j);changed=True;break
            if changed:break
        if not changed:break
    return dict(status='REDUCED',maps=[sorted(r['arrows'].items()) for r in rows],origins=[r['origins'] for r in rows],proofs=proofs)
def merged_solve(maps,p=83,cap=10):
    merged=merge_rows(maps)
    if merged['status']=='UNSAT':return dict(status='UNSAT',merge=merged)
    z=solve(merged['maps'],p,cap=cap,engine='cp')
    if z['status']=='SAT':z['parameters']=verify(maps,z['phi'],p)
    z['merge']=merged;return z
def refine(maps,initial,groups=None,cap=10):
    start=time.monotonic();z=json.loads(json.dumps(initial));groups=groups or [[i] for i in range(len(maps))];ng=len(groups);newcuts=[];calls=[]
    if z['status']=='EXACT':return z
    while time.monotonic()-start<cap:
        model=cp_model.CpModel();v=[model.new_bool_var(f'g{i}') for i in range(ng)]
        for cut in z['cuts']:model.add(sum(v[i] for i in cut['groups'])<=len(cut['groups'])-1)
        model.maximize(sum(v));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=min(1,max(.001,cap-(time.monotonic()-start)));status=s.solve(model)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        z['upper']=min(z['upper'],math.floor(s.best_objective_bound+1e-6));chosen=[i for i in range(ng) if s.value(v[i])];z['upper_candidate']=chosen
        if z['upper']==z['lower']:break
        ids=[i for k in chosen for i in groups[k]];dec=merged_solve([maps[i] for i in ids],cap=max(.001,cap-(time.monotonic()-start)))
        calls.append(dict(selected=chosen,status=dec['status'],reduced_maps=len(dec['merge'].get('maps',[])),merge_proofs=len(dec['merge']['proofs'])))
        if dec['status']=='SAT':
            z.update(lower=len(chosen),selected=chosen,phi=dec['phi']);break
        if dec['status']=='CAPPED':break
        proof=dict(groups=chosen,proof=dict(kind='equivalent_merge_exhaustion',selected=chosen,merge=dec['merge'],decision={k:v for k,v in dec.items() if k not in ('merge','phi','parameters')}))
        z['cuts'].append(proof);newcuts.append(proof)
    z['status']='EXACT' if z['lower']==z['upper'] else 'CAPPED';z['refinement_seconds']=time.monotonic()-start;z['refinement_calls']=calls
    verify([maps[i] for j in z['selected'] for i in groups[j]],z['phi'])
    return z
def checks():
    clock('equivalent_merge_checks_before');rng=random.Random(1282030000000);rows=[]
    lib=ctypes.CDLL(str(G/'brute.dylib'));fn=lib.brute;P=ctypes.POINTER(ctypes.c_int);fn.argtypes=[ctypes.c_int,ctypes.c_int,P,P,ctypes.POINTER(ctypes.c_uint64)];fn.restype=ctypes.c_int
    def brute(maps,p):
        arr=lambda xs:(ctypes.c_int*len(xs))(*xs)
        nn=ctypes.c_uint64();return bool(fn(p,len(maps),arr(list(map(len,maps))),arr([v for m in maps for e in m for v in e]),ctypes.byref(nn)))
    for i in range(510):
        p=(7,11,13)[i%3];phi=rng.sample(range(p),p);inv=[phi.index(x) for x in range(p)];a=rng.randrange(1,p);b=rng.randrange(p);full=[(x,inv[(a*phi[x]+b)%p]) for x in range(p)]
        m1=rng.sample(full,p-2);m2=rng.sample(full,p-2);m3=[(y,x) for x,y in rng.sample(full,p-2)]
        maps=[m1,m2,m3];merged=merge_rows(maps);assert merged['status']=='REDUCED';verify(merged['maps'],phi,p)
        before=solve(maps,p,cap=2);after=solve(merged['maps'],p,cap=2);assert before['status']==after['status']=='SAT'
        # Independent exhaustive oracle, previously validated, checks random
        # partial bijections before/after merging, including contradictions.
        rand=[list(zip(rng.sample(range(p),p-1),rng.sample(range(p),p-1))) for _ in range(3)];r=merge_rows(rand);before=solve(rand,p,cap=2);after=solve(r['maps'],p,cap=2) if r['status']=='REDUCED' else dict(status='UNSAT');assert before['status']==after['status'] and before['status']!='CAPPED';assert brute(rand,p)==(after['status']=='SAT')
        rows.append(dict(case=i,p=p,positive_maps_after=len(merged['maps']),random_status=before['status']))
    dump('MERGE_CHECKS',dict(passed=True,positive_sets=510,random_sets=510,disagreements=0,code=pin(Path(__file__)),rows=rows,scope='Semantic equivalence only; no thresholds, sources, plants or original primary outputs changed.'))
    clock('equivalent_merge_checks_complete',sets=1020)
if __name__=='__main__':checks()
