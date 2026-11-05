from ac1066_common import *
from ac1066_census import Census

def main():
 assert read(R/'CALIBRATION1066.json')['status']=='PASS','Synthetic calibration must pass before any Eye-parent null construction.'
 clock('stage1_price_before');nulls=read(R/'PRICE_NULL_INPUT_SEAL1066_A27.json')['nulls'];ds=read(G/'eye_decoys_A27.json')[:16];prices=[]
 with Census(27)as b:
  for i,n in enumerate(nulls):
   p=read(n['packet']['path'])
   for j,d in enumerate(ds):prices.append(b.call(f'price_null{i}_{j}',dict(n=83,a=27,ct=p['ct'],cr=d['cr'],cap=60),'price_null',j))
 cal=read(R/'CALIBRATION1066.json');mean=sum(s['wall_seconds']for s in prices)/len(prices);mx=max(s['wall_seconds']for s in prices);m=clock('stage1_price_complete',mean=mean,max=mx)
 # All calls are bounded exhaustive propagation, so use a conservative per-entry
 # observed maximum plus 50% and fixed startup allowance, not a naming-search cap.
 per=max(mx,cal['decoy_max_wall_seconds'])*1.5;four=512*6*per+120;two=512*4*per+120;remaining=(150-m)*60;nnull=4 if four<=remaining else 2
 menu=read(R/'PINS1066.json')['subset_hash_only'];assert sha(menu['path'])==menu['sha256'];entries=read(menu['path']);assert len(entries)==512
 for e in entries:assert list(map(len,e['prefixes']))==SHAPE
 # No fitting or scoring: exact existing entries and frozen source-position decoys.
 write(R/'PRICE1066.json',dict(null_entry_calls=32,null_mean_wall_seconds=mean,null_max_wall_seconds=mx,null_native_seconds=sum(s['seconds']for s in prices),decoy_mean_wall_seconds=cal['decoy_mean_wall_seconds'],decoy_max_wall_seconds=cal['decoy_max_wall_seconds'],per_entry_projection_seconds=per,projected_four_nulls_plus_real_and_decoy_seconds=four,projected_two_nulls_plus_real_and_decoy_seconds=two,selected_null_menus=nnull,remaining_stage2_seconds=remaining,price_seeds=[1066200000,1066200001],eye_parent_censused=False))
 write(R/'FREEZE1066.json',dict(status='FROZEN_BEFORE_STAGE2',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='Fixed A4, all729 x,k roots; free bijective83card naming; nine independent resets; unchanged1019forced propagation only.',engine=pin(ROOT/'scripts/hy1019_engine.cpp'),wrapper=pin(ROOT/'scripts/cr1033_roots.cpp'),binary=pin(G/'ac1066_census'),actions=pin(G/'tables/A27.actions'),entries=menu,entry_list_hash=menu['sha256'],decoys=pin(G/'eye_decoys_A27.json'),decoy_list_hash=sha(G/'eye_decoys_A27.json'),null_builder=pin(ROOT/'scripts/hy1019_eye_nulls.py'),null_seeds=[1066300000+i for i in range(nnull)],run_order=[f'null{i}:entries0..511'for i in range(nnull)]+['push allnull outputs seal','real:entries0..511','decoy:entries0..511'],root_order='numeric x then k, all729, no ranking',shape=SHAPE,stop_utc=(START+dt.timedelta(minutes=150)).isoformat(),no_naming_or_language=True,per_call_cap_seconds=60,stop_behavior='Complete current deterministic census, seal completed prefix, no retries; exact untouched resume range.',verdict_rule='EYE_PARTIAL if incomplete; EYE_ALL_DIE if no real entry survives; else SURVIVORS_EXCESS only if real entry-survival rate exceeds both decoy and pooled null rate with separate one-sided Fisher exact p<=.01; otherwise SURVIVORS_LIKE_DECOYS.',statistics_scope='Fixed, potentially dependent menu-entry comparisons; no population independence or universal model-exclusion claim.',calibration=pin(R/'CALIBRATION1066.json'),price=pin(R/'PRICE1066.json'),stage2b='Only after A27 census and >=25minutes before150min cutoff; same pinned wrapper supportsA30, two fresh Finnish truth controls and two fresh null menus first; separate freeze required.'))
 clock('stage1_freeze_complete',null_menus=nnull)
if __name__=='__main__':main()
