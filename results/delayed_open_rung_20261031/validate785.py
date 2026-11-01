print('785_VALIDATOR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler785 import *
from consumers785 import *
clock('validation_before')
from generate785 import plant
from instruments785 import reference
replays=[];recounts=[]
for cell in PRIMARY:
 rr=[r for r in read('COHORT.json') if r['cell']==cell and r['fresh']]
 assert len(rr)==8
 for r in rr[:4]:
  pk=packet(r['tag']);new,ans=plant(pk['params'],r['tag']);assert objsha(new)==objsha(pk)==r['input_sha'];replays.append(dict(tag=r['tag'],cell=cell,object_sha=objsha(new),pass_=True))
 for r in rr:
  pk=packet(r['tag']);s=shape(pk);ans=read(f"generated/evaluator/{r['tag']}.json");assert s['labels']==len(set(flatten(pk['ciphertext'])))==r['labels'] and s['shape']=='OPEN' and positions(ans['key'],pk['ciphertext'],True)==ans['plaintext'];dec=dl(ans['key'],pk['ciphertext']);ref=reference(ans['key'],pk['ciphertext']);assert dec==ref
  if not dec['capped']:assert dec['DL']==sum(pk['params']['lengths'])
  recounts.append(dict(tag=r['tag'],cell=cell,labels=s['labels'],f=s['f'],shape=s['shape'],DL=dec['DL'],nodes=dec['nodes'],capped=dec['capped'],reference_equal=True,DL_kind='lower bound' if dec['capped'] else 'observed full depth'))
save('PACKET_REGEN.json',replays);save('SHAPE_DL_RECOUNT.json',recounts)
before=read('FINAL_LABEL.json');rows=read('GRADE_ROWS.json');census=read('CENSUS_SUMMARY.json');assert len(rows)==64 and len(read('CENSUS_ROWS.json'))==24
empty=D/'generated/rebuild';assert not empty.exists();empty.mkdir();res=finalize(D/'CONTROL_LEDGER.json',rows,census);validate(res,D/'CONTROL_LEDGER.json',rows);(empty/'FINAL_LABEL.json').write_text(json.dumps(res,sort_keys=True));(empty/'TABLES.md').write_text(render(res));assert objsha(res)==objsha(before) and (empty/'TABLES.md').read_text()==(D/'TABLES.md').read_text()
rehearsal=read('LABEL_REHEARSAL.json');assert len(rehearsal)==34
for f in rehearsal:
 name=f"generated/controls/{f['family']}_{f['label']}_{f['n']}.state.json";rr=read(name.replace('.state','.rows'));rrres=finalize(D/name,rr);validate(rrres,D/name,rr);assert objsha(rrres)==f['result_sha'] and hashlib.sha256(render(rrres).encode()).hexdigest()==f['renderer_sha']
 (empty/(f['family']+'_'+f['label']+'_'+str(f['n'])+'.json')).write_text(json.dumps(rrres,sort_keys=True))
pilot=read('PILOT_ROWS.json');assert len(pilot)==8;actual_gate=read('INSTRUMENT_GATE.json');rigok=sum(r['classes']>0 for r in actual_gate['rig'])>=1
assert actual_gate['methods']=={fam:{m:sum(r['status']=='FOUND' for r in pilot if r['cell']==('R4' if fam=='R' else 'I4') and r['method']==m)==2 and rigok for m in METHODS} for fam in ['R','I']}
pins=read('INPUT_PINS.json');assert all(sha(REPO/r['path'])==r['sha256'] for r in pins)
seal0=read('PRE_MAIN_SEAL.json');changed={p:dict(before=h,after=sha(D/p)) for p,h in seal0['files'].items() if sha(D/p)!=h};assert set(changed)<=set(['CONTROL_LEDGER.json'])
save('VALIDATION.json',dict(primary_regenerations=len(replays),all_primary_recounts=len(recounts),row_counts=dict(grade=len(rows),census=len(read('CENSUS_ROWS.json')),label_rehearsals=len(rehearsal),pilots=len(pilot)),canonical_rebuild_equal=True,renderer_equal=True,instrument_rebuild_equal=True,pins_unchanged=True,pre_main_code_changes=changed,repairs=read('REPAIRS.json'),startup_stalls=sum(1 for _ in (D/'STARTUP_STALLS.jsonl').open()) if (D/'STARTUP_STALLS.jsonl').exists() else 0,checkpoint=clock('validation_checkpoint')))
