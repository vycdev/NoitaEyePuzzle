"""The single allowed logic repair: complete raw-packet adapter coverage."""
from analysis739 import *
from second739 import verify
from slow739 import slow_detect,slow_floors,slow_lags
from reducers644 import primary,independent,compare

def run():
 clock('repair_full_score_controls_before');g=G/'full_score_control';g.mkdir(exist_ok=False);ts=balanced(739091000,4);jobs=[dict(id=a,trial=t,stage='full_score_control',fixture_case=profile,null=False) for t in (ts[0],ts[1]) for a in ARMS for profile in ('fullmask','shortmask','zero_returns')];save('jobs.json',jobs,g);node('fixture_worker739.cjs',g/'jobs.json',g/'packets.jsonl');seen=[];mutants=[]
 for p in rows(g/'packets.jsonl'):
  r=score(p);verify(p);H=slow_detect(p['S']);assert H==p['H'];f=slow_floors(p['S'],H)
  for k,v in f.items():assert r[k]==v,(k,r[k],v)
  a=primary(p['S'],H,C);b=independent(p['S'],H);compare(a,b)
  for k in ('R','J','M','lag_counts','opportunities','first_counts','risk_counts','Lmax','N4','N8','RF','E8'):assert r[k]==a[k],(p['id'],p['fixture_case'],k,r[k],a[k])
  # At a pure C fixture every aligned ciphertext equality is exactly its input equality.
  hits,opp=slow_lags(p['pt']);assert [r['lag_counts'],r['opportunities']]==[hits,opp]
  mask=''.join('1' if x==y else '0' for x,y in zip(p['pt'][0],p['pt'][1]));assert mask==r['E1W1_mask'];expected=mask[:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13;assert r['exact_mask']==expected
  if p['fixture_case']=='fullmask':
   assert r['exact_mask'] and r['E1W1_Lmax']==13 and r['run13'] and r['Lmax']==13
   assert (r['Lmax']>=14)!=r['run13']
  if p['fixture_case']=='shortmask':
   assert not r['exact_mask'] and r['E1W1_Lmax']==12 and not r['run13'];assert (mask[:48]==('1'*24+'0'*4+'1'*4+'0'*4+'1'*13)[:48])!=r['exact_mask'];mutants.append('mask consumer silently compares48 rather than49')
  if p['fixture_case']=='zero_returns':
   assert r['S2']==0 and r['E8'] is None and not r['run13'] and sum(r['first_counts'])==0
   assert 0!=r['E8'];mutants.append('undefined E8 silently replaced by zero')
  else:
   assert any(r['first_counts'][:4]) and any(r['first_counts'][4:8]);assert [36]*64!=r['risk_counts'];assert a['first_event_H']!=sum(r['first_counts'][4:8])/sum(r['first_counts'][:4]);mutants+=['first-risk consumer ignores prior returns','13-run consumer raises threshold to14']
   # Actual shifted first-return counter, reading unchanged ciphertext.
   wrong=[0]*64
   for s,t in itertools.combinations(p['S'],2):
    d=C.lcp(s,t);first=next((i for i in range(d,min(d+64,len(s),len(t))) if s[i]==t[i]),None)
    if first is not None:wrong[first-d]+=1
   assert wrong!=r['first_counts'];mutants.append('first-return consumer includes fork as lag1')
  assert r['E']==E_reduce(r) and r['group_corner']==corner_reduce(r) and r['joint']==joint_reduce(r)
  seen.append(dict(id=p['id'],trial=p['trial'],profile=p['fixture_case'],S2=r['S2'],E8=r['E8'],mask=r['exact_mask'],run13=r['run13']))
 save('FULL_SCORE_REPAIR_CONTROLS.json',dict(status='PASS',full_nine_body_packets=len(seen),natural_blocks=0,raw_packet_to_all_derived_flags=True,actual_faulty_consumers=sorted(set(mutants)),rows=seen,production_consumer='Unchanged analysis739.score; unchanged complete independent counters/physical codec.'))
 # Rehearse the SAME complete validation adapter, including nulls and real seed regeneration.
 g=G/'adapter_fixture';g.mkdir(exist_ok=False);jobs=[]
 for i,t in enumerate(balanced(739092000,16)):
  for a in ('K0','CAGE_COMMUTATOR_c32'):jobs.append(dict(id=a,trial=t,stage='adapter_fixture',fixture_case=('fullmask','shortmask','zero_returns')[i%3],null=True))
 save('jobs.json',jobs,g);node('fixture_worker739.cjs',g/'jobs.json',g/'packets.jsonl');ps=list(rows(g/'packets.jsonl'));last=None;parents={};chars=0
 with (g/'rows.jsonl').open('w') as f:
  for p in ps:
   if p['trial']!=last:parents={};last=p['trial']
   if p['control']:S.null_verify(p,parents[p['parent_id']])
   else:parents[p['id']]=p;chars+=verify(p)
   f.write(json.dumps(score(p),sort_keys=True,allow_nan=False)+'\n')
 save('ADAPTER_FIXTURE_PRIMITIVES.json',dict(status='PASS',originals=32,nulls=32,physical_characters=chars,synthetic_not_natural=True))
 from validate_repair739 import audit
 v=audit('adapter_fixture');assert v['slow_carriers']==64 and v['regenerated_packets']==32
 save('COMPLETE_ADAPTER_REHEARSAL.json',dict(status='PASS',before_replacement_source_blocks=True,fixture='64 raw serialized carriers /16 balanced synthetic blocks,32 actual protected nulls',all_score_fields=True,all_physical_and_null_adapters=True,all_slow_audit_adapters=True,full_seed_regeneration=True,production_validator='validate_repair739.audit; exact original numerical audit code, factory injection for synthetic rehearsal only'))
 clock('repair_full_score_controls_checkpoint')
if __name__=='__main__':run()
