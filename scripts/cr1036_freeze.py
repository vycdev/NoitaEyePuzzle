from cr1036_models import *
from cr1036_nulls import null
clock('stage1_generate_before')
assert not(R/'VARIANTS1036.json').exists()
# Earlier rule tables are rebuilt from pinned definitions in this task's storage.
legacy=dict(functools=functools,itertools=itertools,tablepath=tablepath)
definitions(ROOT/'scripts/cr1033_models.py',['readers','multiplier','pull','table'],legacy)
excluded=[]
for model in ['BASE','PRETURN','RESERVEWEAVE','READLACE','HINGESELECT','SPACECAST']:
 p=legacy['table'](model);c,u=canonical_table(p);excluded.append(dict(id=model,table=pin(p),equivalence_hash=c,unanchored_roots=u))
base=table('A4');assert sha(base)==excluded[0]['table']['sha256'],'A4 reconstruction differs from pinned source'
seen_full={z['table']['sha256']:z['id']for z in excluded};seen_eq={z['equivalence_hash']:z['id']for z in excluded};rows=[];unique=[]
for v in VARIANTS:
 p=table(v['id']);h=sha(p);eq,u=canonical_table(p)
 dup=seen_full.get(h)or seen_eq.get(eq)
 row=dict(**v,table=pin(p),full_table_sha256=h,equivalence_hash=eq,unanchored_roots=u,status='DROP_EQUIVALENT'if dup else'UNIQUE',equivalent_to=dup)
 rows.append(row)
 if not dup:seen_full[h]=v['id'];seen_eq[eq]=v['id'];unique.append(v['id'])
 clock('stage1_generate_progress',variant=v['id'],unique=len(unique))
write(R/'VARIANTS1036.json',dict(status='FROZEN_BEFORE_EYE_ACCESS',generated=len(rows),unique=len(unique),unique_ids=unique,variants=rows,excluded_prior=excluded,component_list=['conditional bank pull rotation b+x','conditional reserve pull rotation3b+x','unconditional common pull turn+1'],baseline='b=(letter+k)%27; branch b!=0; bank even sites0..52, reserve remaining sites; B,R,T pull composition; reader c at2*((c+k)%27), conjugated to chart3*c.',generator=pin(ROOT/'scripts/cr1036_models.py'),neighbourhood='Exactly one listed field edit: bank/reserve shift offset +/-1,+/-2; turn1 offset +/-1,+/-2; each rotation reversed; either adjacent pair swapped; letter action index +/-1 or negated; zero turn off; literal SPACE turn off; zero shuffle enabled; reader m in2,4,5,7,8; each B/R/T omitted. Exhaustive over this declared finite edit alphabet, not every conceivable changed rule.',ranking='Stable generation order within rank: rank0 +/-1 rotation offsets;rank1 adjacent order,direction,index slips;rank2 +/-2 offsets;rank3 zero/SPACE/guard;rank4 reader multipliers;rank5 omissions.',equivalence='Full byte hash first, then anchored canonical action graph under simultaneous site relabelling fixing every named reader, separately for every x,k root. Canonical BFS starts from ordered readers and uses letter-labelled directed action edges. All reached sites have canonical names. Unreached roots use exact raw bytes, preventing unsupported merges. No keyword-domain reindex quotient is asserted.',eye_payload_read=False))
clock('stage1_variants_frozen',generated=len(rows),unique=len(unique))
