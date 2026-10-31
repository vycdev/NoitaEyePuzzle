from core752 import *
from main752 import tables
from place752 import placement_label
from validate750 import bfs_shape
from slow747 import slow_detect,slow_floors,slow_lags

def regenerate(stage,n=8):
 jobs0=load(G/stage/'jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs0))[:n];jobs1=[q for q in jobs0 if q['trial'] in trials];d=G/(stage+'_seed_replay');d.mkdir(exist_ok=True)
 with (d/'sources.jsonl').open('w') as f:
  for q in jobs1:
   if q.get('plan'):
    if q['placement'].startswith('PERMUTED_') and 'class_histogram' in q['plan']:q['plan']['class_histogram']={int(k):v for k,v in q['plan']['class_histogram'].items()}
    S.PLANS.append(q['plan'])
   b=S.generate(q['trial'],q['w'],q['placement'])
   if q.get('plan'):S.PLANS.pop()
   f.write(json.dumps(dict(**q,source=b),separators=(',',':'))+'\n')
 with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker750.cjs'),str(d/'sources.jsonl'),str(d/'packets.jsonl'),str(min(time.time()+900,DEADLINE-300))],check=True,stdout=f,stderr=f,timeout=900)
 old={(p['trial'],p['id']):objsha(p) for p in stream(G/stage/'packets.jsonl') if p['trial'] in trials};new={(p['trial'],p['id']):objsha(p) for p in stream(d/'packets.jsonl')};assert old==new
 return dict(blocks=n,objects=len(old),canonical_object_hash=objsha(sorted([list(k)+[v] for k,v in old.items()])))

def validation():
 clock('validation_before');t0=time.monotonic();d=G/'empty_rebuild';d.mkdir(exist_ok=True);audits={};scored=0
 for stage in ('pilot','main','placement'):
  tstage=time.monotonic();stored={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};rows=[];slow=[];selected=list(dict.fromkeys(q['trial'] for q in load(G/stage/'jobs.json')))[:16]
  for p in stream(G/stage/'packets.jsonl'):
   r=A.score(p);r['cm_gate_audit']=gates(r);assert r==stored[p['trial'],p['id']];rows.append(r);scored+=1
   if stage=='main' and p['trial'] in selected:
    H=slow_detect(p['S']);canon=lambda hh:sorted(hh,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']));assert canon(H)==canon(p['H']);ss=bfs_shape(H);assert ss==sorted(r['component_sizes']);lags,opps=slow_lags(p['S']);assert (lags,opps)==(r['lag'],r['opportunities']);fl=slow_floors(p['S'],H)
    for f in FLOORS:assert fl[f]==r[f]
    slow.append([p['trial'],p['id'],r['R'],r['J'],r['M']])
  validate_rows(rows,load(G/stage/'expected.json'))
  if stage=='main':
   z=tables(rows,load(P/'MAIN_ALLOCATION.json')['arms'],load(G/stage/'expected.json'));save('MAIN_TABLES.json',z,d);assert objsha(load(d/'MAIN_TABLES.json'))==objsha(load(P/'MAIN_TABLES.json'));assert renderer(z)==(P/'MAIN_TABLES.md').read_text()
  else:
   name='PILOT_TABLES.json' if stage=='pilot' else 'PLACEMENT_TABLES.json';z=stats(rows);save(name,z,d);assert objsha(load(d/name))==objsha(load(P/name))
  regen=regenerate(stage);audits[stage]=dict(status='PASS',rows_rescored=len(rows),slow_blocks=16 if stage=='main' else 0,slow_rows=len(slow),slow=slow,seed_regeneration=regen,canonical_JSON_equal=True,whole_block_resamples=2000,seconds=time.monotonic()-tstage);save(stage.upper()+'_VALIDATION.json',audits[stage]);clock('validation_'+stage+'_checkpoint')
 save('VALIDATION.json',dict(status='PASS',stages=audits,all_rows_rescored=scored,all_blocks_physical='each stage CHECKPOINT: independent physical codec and independent null-channel inverse',seconds=time.monotonic()-t0));clock('validation_checkpoint')
if __name__=='__main__':validation()
