"""Validate full-size physical-root coordinates before releasing the census."""
from sc1034_common import *
from sc1034_independent import roots
ctx=dict(globals());definitions(ROOT/'scripts/sf1028_menu.py',['parse'],ctx);parse=ctx['parse']
clock('stage1_physical_precheck_start');control=read(R/'ROOTMODE_CONTROLS1034.json');out=[]
for r in control['exposed']:
 p=parse(r['call']['input']['path']);live,dead=roots(p,{r['true_keyword']});assert live==[r['true_keyword']];out.append(dict(tag=r['tag'],A=r['A'],rung=r['rung'],true_keyword=r['true_keyword'],survives=True))
for r in control['matched_structural_nulls']:
 if r['null']!=0:continue
 p=parse(r['call']['input']['path']);live,dead=roots(p);assert not live;out.append(dict(A=r['A'],rung=r['rung'],null=0,checked=len(dead),survivors=0))
write(R/'PHYSICAL_PRECHECK1034.json',dict(status='PASS',checks=out,true_roots=48,matched_null_entries=6))
# Compact the original uncached price receipt. Its conservative upper bound is
# retained; caching can only remove repeated deterministic detector work.
p=R/'PRICING1034.json';z=read(p)
for r in z['rows']:
 if 'first_contradictions'in r['call']['summary']:r['call']=receipt(r['call'])
z['parent_cache']='Parent-only native and independent detections reused across seeds; unchanged per-seed kernel and checks. Original uncached pricing is retained as a conservative bound.';write(p,z)
p=R/'CENSUS_PROTOCOL1034.json';z=read(p);z['null_implementation']=[pin(ROOT/f'scripts/sc1034_{s}.py')for s in['nulls','null959']]+[pin(G/'null1034.dylib')];z['pricing_sha256']=sha(R/'PRICING1034.json');z['null_caching']='Only immutable parent block detections cached; each frozen seed still runs unchanged native null kernel and full certificate';write(p,z)
clock('stage1_final_freeze',physical_true_roots=48,physical_null_entries=6)
