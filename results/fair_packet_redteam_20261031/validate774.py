print('774_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
from sampler774 import dl,draw
clock('validation_before');start=time.process_time();model=load('validator_model774',OLD/'generated/code/model518.py')
cohort=read('COHORT.json');fresh=[r for r in cohort if r['fresh']];assert len(fresh)==32
# Separate label/shape recount without calling the original shape classifier.
checks=[]
for cell in CELLS:
 for r in [r for r in fresh if r['cell']==cell][:4]:
  pk=packet(r['tag']);p=pk['params'];flat=[c for body in pk['ciphertext'] for c in body];distinct=len(set(flat));label=('CLOSED' if distinct<=p['f'] else 'OPEN')+f'_A{p["a"]}';assert label==cell
  regenerated,ans=model.plant(p,r['tag']);regen={'tag':r['tag'],'params':p,'ciphertext':regenerated['ciphertext']};assert objsha(regen)==r['input_sha']
  # Python DFS written independently of the C++ state representation.
  k=draw(p,__import__('random').Random(774300000+r['tag']));nodes=0;best=0;binding={};used=set();path=[];L=len(flat);starts=set();at=0
  for body in pk['ciphertext']:starts.add(at);at+=len(body)
  def visit(depth,cards):
   nonlocal_dummy=None
   global nodes,best
   if nodes>=20000:return
   nodes+=1;best=max(best,depth)
   if depth==L:return
   if depth in starts:cards=list(range(p['n']))
   c=flat[depth]
   for j,site in enumerate(k['read']):
    card=cards[site];fresh0=c not in binding
    if (fresh0 and card in used) or (not fresh0 and binding[c]!=card):continue
    if fresh0:binding[c]=card;used.add(card)
    visit(depth+1,[cards[x] for x in k['actions'][j]])
    if fresh0:del binding[c];used.remove(card)
    if best==L or nodes>=20000:return
  visit(0,list(range(p['n'])));x=dl(k,pk['ciphertext']);assert best==x['DL']
  checks.append(dict(tag=r['tag'],distinct=distinct,shape=label,regenerated_object_sha=objsha(regen),DL=best,capped=x['capped']))
# All scientific output row counts are asserted before rebuilding any verdict table.
rows=read('GRADE_ROWS.json');census=read('CENSUS_ROWS.json');assert len([r for r in rows if r['fresh'] and r['method']=='sampler'])==32;assert len([r for r in rows if r['fresh'] and r['method']=='kissat404'])==32;assert len(census)==32
assert all(r['first_class_cpu']<=r['cap_cpu'] for r in rows if r.get('first_class_cpu') is not None)
empty=D/'generated/empty_rebuild';assert not empty.exists();empty.mkdir()
for src in ['CONTROL_LEDGER.json','CONTROL_LEDGER.json.sha256','GRADE_ROWS.json','CENSUS_ROWS.json']:(empty/src).write_bytes((D/src).read_bytes())
x=finalize(empty/'CONTROL_LEDGER.json',json.loads((empty/'GRADE_ROWS.json').read_text()),json.loads((empty/'CENSUS_ROWS.json').read_text()));validate(x);assert objsha(x)==objsha(read('FINAL_LABEL.json'));assert render(x)==(D/'TABLES.md').read_text();(empty/'FINAL_LABEL.json').write_text(json.dumps(x,sort_keys=True));(empty/'TABLES.md').write_text(render(x))
rebuilds=[]
for filename in ['AUDIT_STATUS.json','CNF_ADMISSION.json','PILOT_STATUS.json','CONTROL_LEDGER.json']:
 original=read(filename);rebuilt=json.loads(json.dumps(original))
 if filename=='AUDIT_STATUS.json':
  d=read('DECODER_256.json');rates=read('RATE_REPLAY.json');one=read('ONE_HOLE_A4.json');kk=read('K0_AUDIT.json');assert len(rates)==14 and len(kk)==64
  rebuilt['pass_all']=d['keys']==256 and d['DL_nodes_caps_bindings_text_identical'] and all(r['matches_exactly'] for r in rates) and read('BRUTE_N6.json')['all_match'] and read('BRUTE_N7.json')['all_match'] and one['identity_fail']==0 and one['stream_fail']==0 and all(r['core_pairs']['all_reencrypt'] for r in kk)
 elif filename=='CNF_ADMISSION.json':
  rr=read('CNF_ADMISSION_ROWS.json');assert len(rr)==8;rebuilt.update(label='CNF_ADMITS' if all(r['SAT'] for r in rr) else 'CNF_NARROWER',classes=len(rr),rows=rr)
 elif filename=='PILOT_STATUS.json':
  rr=read('PILOT_ROWS.json');assert len(rr)==10
  rebuilt['instruments']={'kissat404':sum(r['first_class'] for r in rr if r['method']=='kissat404')>=1,'sampler':sum(r['first_class'] for r in rr if r['method']=='sampler')>=5 and all(r['first_class'] for r in rr if r['method']=='sampler_oracle')}
 elif filename=='CONTROL_LEDGER.json':
  repairs=read('REPAIRS.json');rebuilt['repairs']={kind:sum(r.get('counted',False) and r['kind']==kind for r in repairs) for kind in ['logic','no_value','formatting']};rebuilt['audit_pass']=read('AUDIT_STATUS.json')['pass_all'] and read('K0_DIAL_AUDIT.json')['passed'];rebuilt['instruments']=read('PILOT_STATUS.json')['instruments'];rebuilt['cnf']=read('CNF_ADMISSION.json')['label'];rebuilt['first_cohort_started']=bool(read('DRAW_LEDGER.json'))
 assert objsha(original)==objsha(rebuilt);(empty/filename).write_text(json.dumps(rebuilt,sort_keys=True));rebuilds.append(filename)
# A separately expressed primary-label recount, independent of the production reducer.
state=ledger_load(D/'CONTROL_LEDGER.json');done={m:0 for m in ['kissat404','sampler']};success=set()
for row in rows:
 if row.get('fresh') and row['cell']=='OPEN_A4' and row['method'] in done:
  if row['status']!='NOT_RUN':done[row['method']]+=1
  if row.get('first_class_cpu') is not None:success.add(row['tag'])
if not state['controls_pass'] or state['repairs']['logic']>2 or state['repairs']['no_value']>4 or state['repairs']['formatting']>3:independent_label='FAILED_CONTROL'
elif max(done.values())<8:independent_label='INCOMPLETE'
elif not state['audit_pass']:independent_label='AUDIT_FAULT'
elif not any(state['instruments'].values()):independent_label='INSTRUMENT_WEAK'
elif len(success)>=6:independent_label='OPEN_SOLVED'
elif len(success)>=2:independent_label='OPEN_PARTIAL'
else:independent_label='OPEN_WALL'
assert independent_label==x['label']
for pin in read('INPUT_PINS.json'):assert sha(REPO/pin['path'])==pin['sha256']
save('VALIDATION.json',dict(independent_shape_DL_regeneration=checks,packets=16,row_counts=dict(first=len(rows),census=len(census)),canonical_final_json_equal=True,renderer_equal=True,verdict_rebuilds=rebuilds,independent_primary_label=independent_label,all_original_pins_unchanged=True,repair_rows=read('REPAIRS.json'),startup_stalls=(D/'STARTUP_STALLS.jsonl').read_text().splitlines() if (D/'STARTUP_STALLS.jsonl').exists() else [],cpu=time.process_time()-start,checkpoint=clock('validation_checkpoint')))
