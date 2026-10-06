from __future__ import annotations
import hashlib, importlib.util, json, random, time
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
pins=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8'))['source_hashes']
def load(rel,name):
    p=ROOT/rel
    if hashlib.sha256(p.read_bytes()).hexdigest()!=pins[rel]: raise RuntimeError('source hash changed: '+rel)
    sp=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
core=load('scripts/hold_priced_bound_v3.py','priced_v3')
group=load('scripts/hold_length_group_bound.py','group_bound')
SEED=2026100633; rng=random.Random(SEED); started=time.monotonic(); cases=[]; records=0
for ci in range(24):
    n=3+ci%4; times={i:{t for t in range(12) if rng.randrange(3)==0} for i in range(n)}
    k=min(2,n); prep=core.prepare(times,k,group)
    zero,zero_raw=core.evaluate_prepared(prep,[F(0)]*prep['u'])
    direct,trace=group.length_partition(prep['groups'],k)
    if zero!=direct or zero_raw!=F(direct): raise AssertionError(('zero branch differs',ci,zero,zero_raw,direct))
    for length in range(1,n+1):
        for copies,mask,m,old_floor,ih,M,imin,imax in prep['records'][length]:
            # Exact f(I), using 0 when both I and M are zero.
            def f(I): return F(I*I,I+2*M) if I+2*M else F(0)
            for x0 in {imin,imax}:
                A,B,D=core._moment_tangent_coeffs(x0,M)
                slope=F(A,D); intercept=F(B,D)
                if slope<0: raise AssertionError(('negative tangent slope',ci,length,x0,M))
                tangent_at_min=slope*imin+intercept
                if tangent_at_min>f(imin): raise AssertionError(('tangent above moment',ci,length,x0,M,imin))
                if (group._ceil if hasattr(group,'_ceil') else lambda x:-((-x.numerator)//x.denominator))(f(imin))>old_floor:
                    raise AssertionError(('old group floor fails dominate moment',ci,length,old_floor,imin,M))
            records+=1
    cases.append({'case':ci,'labels':n,'designated':k,'grouped_bound':direct,'zero_price_bound':zero,'records_checked':sum(len(prep['records'][l]) for l in range(1,n+1))})
elapsed=time.monotonic()-started
if elapsed>60: raise TimeoutError('control cap exceeded')
result={'status':'PASS_ZERO_PRICE_DOMINANCE_CONTROLS','seed':SEED,'cases':cases,'record_endpoint_checks':records,'all_zero_price_bounds_equal_grouped_baseline':True,'elapsed_seconds':elapsed}
(OUT/'controls.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':result['status'],'cases':len(cases),'record_endpoint_checks':records,'elapsed_seconds':elapsed}))
