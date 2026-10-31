print('VALIDATE761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
clock('validation_before',delivery=True);assert load(P/'STAGE3_CHECKPOINT.json')['status']=='PASS'
rows=list(stream(G/'fresh/rows.jsonl'));frame=list(stream(G/'frame_rows.jsonl'));initial=load(P/'FRESH_VALIDATION.json');replays=[];low=load(G/'low_keys.json');target_trials=sorted(set(x['trial']for x in initial['seed_targets']));wanted={(x['trial'],x['arm']):x for x in initial['seed_targets']};original_G=G
with Machine()as M:
 for t in target_trials:
  b=SOURCE.strict_source(t);strict_check(b['pt']);entry=low[b['language']][int(objsha([761000000,'LOW',t]),16)%len(low[b['language']])]
  for p in M.call(dict(source=b,arms=ARMS,low=entry['key'])):
   z=wanted[t,p['arm']];assert objsha(p)==z['packet_hash']and objsha(b)==z['source_hash'];verify(p);replays.append(dict(trial=t,arm=p['arm'],sha256=objsha(p)))
initial.update(seed_replay_status='PASS',seed_replay_sources=len(target_trials),seed_replay_packets=len(replays),seed_replay_balanced_languages=True);save('FRESH_VALIDATION.json',initial);save('SEED_REPLAY.json',dict(status='PASS',rows=replays))
# Rebuild every scientific table into empty storage from serialized rows; no new draws.
empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);summary,instrument,models,power=stage3_tables(rows,frame);arithmetic=transfer_arithmetic(rows+frame);place=eye_placement(rows,models,load(P/'EYE_RECOUNT.json'));verdict=finalizer(rows,place)
rebuilt={'FRESH_TABLES.json':summary,'INSTRUMENT.json':instrument,'MODELS.json':models,'POWER.json':power,'TRANSFER_ARITHMETIC.json':arithmetic,'EYE_PLACEMENT.json':place,'VERDICT.json':verdict}
receipts=[]
for name,value in rebuilt.items():
 save(name,value,empty);assert objsha(load(empty/name))==objsha(load(P/name)),name;receipts.append(dict(table=name,canonical_sha256=objsha(value),status='PASS'))
(empty/'VERDICT.txt').write_text(render(verdict));assert(empty/'VERDICT.txt').read_bytes()==(P/'VERDICT.txt').read_bytes()
# Saved Stage1 tables are recalculated by the actual production script in a fresh empty directory.
import common761 as C
original_save=C.save;old_generated=C.G;C.G=empty/'saved_generated';C.G.mkdir()
def routed_save(n,x,base=P):return original_save(n,x,empty if base==P else base)
C.save=routed_save
try:runpy.run_path(str(P/'stage1_761.py'),run_name='__main__')
finally:C.save=original_save;C.G=old_generated
for name in('MACHINE_BLIND.json','PAIR_PLACEMENT_ARITHMETIC.json','FORK_DEPTH_PROFILE.json','TB3_CANONICAL_ARITHMETIC.json'):
 assert objsha(load(empty/name))==objsha(load(P/name)),name;receipts.append(dict(table=name,canonical_sha256=objsha(load(P/name)),status='PASS'))
# Frozen code and all inherited pins must remain byte identical.
seal=load(P/'STAGE3_SCORE_SEAL.json')
for name,h in seal['code_sha256'].items():assert sha(P/name)==h
for pin in load(P/'INPUT_PINS.json'):assert sha(pin['path'])==pin['sha256']
# Masked E and source/key pairing checks on sixteen balanced packets from each stream.
seen=collections.Counter();independent=0
for p in stream(G/'fresh/packets.jsonl'):
 key=(p['arm'],p['language'])
 if seen[key]>=8:continue
 assert basic(p['S'])==slow(p['S']);strict_check(p['pt']);counts={x:0 for x in range(83)};total=0
 for i in range(9):
  for t in range(OPEN[i],L[i]):counts[p['S'][i][t]]+=1;total+=1
 E=sum(e['cross']and e['lag']<=32 for e in TREE)*sum(n*n for n in counts.values())/total**2
 r=next(r for r in rows if(r['trial'],r['arm'])==(p['trial'],p['arm']));assert abs(E-r['E'])<1e-12;seen[key]+=1;independent+=1
 if all(seen[a,l]==8 for a in ARMS for l in('en','fi')):break
save('VERDICT_stage3_before_production_validation.json',load(P/'VERDICT.json'),G)
seal_ledger(dict(controls_pass=True,production_validation=dict(status='PASS',fresh_sources=initial['sources'],physical_characters=initial['physically_reencrypted_and_decoded_characters'],seed_replay_packets=len(replays),independent_slow_masked_E_packets=independent,canonical_tables=len(receipts),pins_unchanged=True)))
verified_final=finalizer(rows,place);assert verified_final['label']==verdict['label'];save('VERDICT.json',verified_final);save('VERDICT.json',finalizer(rows,place),empty)
(P/'VERDICT.txt').write_text(render(verified_final));(empty/'VERDICT.txt').write_text(render(finalizer(rows,place)))
assert objsha(load(P/'VERDICT.json'))==objsha(load(empty/'VERDICT.json'))
for receipt in receipts:
 if receipt['table']=='VERDICT.json':receipt['canonical_sha256']=objsha(verified_final)
save('ALL_TABLES_REBUILD.json',dict(status='PASS',empty_directory=str(empty.relative_to(ROOT)),tables=receipts,renderer='PASS',fresh_independent_slow_masked_E_packets=independent,frozen_pins_unchanged=True,code_seal_unchanged=True,finalizer_state_sealed_from_actual_production_validation=True))
clock('validation_checkpoint',delivery=True)
