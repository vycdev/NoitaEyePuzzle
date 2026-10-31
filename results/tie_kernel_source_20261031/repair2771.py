print('771_LOGIC_REPAIR2_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
def run():
 clock('logic_repair2_before');native();folder=G/'retired_logic2';folder.mkdir(exist_ok=True)
 oldworker=P/'worker771_before_repair2.cjs';oldworker.write_bytes((P/'worker771.cjs').read_bytes())
 last=None
 for s in stream(G/'main/sources.jsonl'):last=s
 assert last is not None;failed=[]
 laws=['WHOLE_L36_B210',load(P/'CHOSEN.json')['tile']]
 with Node(oldworker)as node:
  for law in laws:
   s=node.call(dict(mode='source',law=law,trial=last['trial']));s.update(index=last['index'],w=2);source_check(s);p=independent_plain(s['pt']);direct=plainstats(s['pt']);assert all(p[f]==direct[f]for f in ['R','J','M','largest'])
   if p['largest']>5:
    save('failing_source_'+str(len(failed))+'.json',s,folder);failed.append(dict(trial=s['trial'],index=s['index'],law=law,source_hash=s['source_hash'],stats=p,largest_components=[c for c in bfs(literal(s['pt']))if len(c)>5]))
 assert failed,'deterministic source-failure replay'
 save('SOURCE_FAILURE_REPLAY.json',dict(status='CONFIRMED',failures=failed,whole_windows_still_exact=True,source_only_before_key_generation=True,old_worker_sha256=sha(oldworker)))
 for name in ['source_audit','frontier','pilot','fixtures','empty_rebuild','main']:
  if(G/name).exists():(G/name).rename(folder/name)
 if(G/'source_predictions.json').exists():(G/'source_predictions.json').rename(folder/'source_predictions.json')
 names=['CONTROL_LEDGER.json','CONTROL_SEAL.json','CONTROL_CHECKLIST.json','FINALIZER_REHEARSAL.json','FAULTY_CONSUMERS.json','PRE_COHORT_SEAL.json','SOURCE_AUDIT.json','SOURCE_PREDICTION_SEAL.json','FRONTIER_TABLES.json','FRONTIER_RANK.json','CHOSEN.json','PILOT_TABLES.json','PILOT_VALIDATION.json','POWER.json','POWER_BOUNDARIES.json','MAIN_FORECAST.json','CONTROL_TABLES_REBUILD.json','MAIN_FREEZE.json','MAIN_ALLOCATION.json','MAIN_STATUS.json','TRIAL_NAMESPACE_FREEZE.json']
 for name in names:
  if(P/name).exists():save(name,load(P/name),folder)
 text=(P/'worker771.cjs').read_text();changes=[('function make(law,trial){','function make(law,trial,attempt=0){'),("const r=rng('source',law,trial),ww=","const r=attempt===0?rng('source',law,trial):rng('source',law,trial,'validity_retry',attempt),ww="),('out=make(q.law,q.trial);','out=make(q.law,q.trial,q.attempt||0);')]
 for a,b in changes:assert text.count(a)==1,a;text=text.replace(a,b)
 (P/'worker771.cjs').write_text(text)
 r=load(P/'REPAIRS.json');r['logic'].append(dict(number=2,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),event='SOURCE_VALIDITY_BEFORE_CIPHER',detail='A genuine unintended whole-book repeat joins a literal class above5. Apply only the named source constraints before any key/cipher is consulted: largest<=5, R/J15%, no same-clock24. Whole quotations, first-fork letters, source dials, machines, keys, nulls and CM unchanged. Entire affected cohorts and partial main retired; fresh ranges redrawn.',retired_path=str(folder.relative_to(ROOT)),fresh_bases=dict(source_audit=771510000,frontier=771520000,pilot=771530000,main=771700000,report_overlap=771800000,report_low=771900000)));save('REPAIRS.json',r)
 from control771 import run as controls
 controls()
 save('LOGIC_REPAIR2_FREEZE.json',dict(status='SEALED_BEFORE_REDRAW',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),repairs=sha(P/'REPAIRS.json'),code={f.name:sha(f)for f in P.iterdir()if f.suffix in ['.py','.cjs','.cpp']},settings_sha256=sha(P/'SETTINGS.json'),source_conditioning='Raw candidate construction/dials remain767-based. Acceptance now conditions on the explicitly required source checks. This is a conditional source replication, not an unconditioned767 replication; rejection counts and candidate hashes are reported. No n5, S2, ciphertext or key selection.'))
 from source771 import run as source
 source();save('PRE_COHORT_SEAL.json',dict(status='SEALED_REPAIR2_BEFORE_CIPHER',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),controls=sha(P/'CONTROL_LEDGER.json'),source_prediction=sha(P/'SOURCE_PREDICTION_SEAL.json'),settings=sha(P/'SETTINGS.json')))
 from campaign771 import frontier,pilot,main
 frontier();pilot()
 from power771 import serialized_parity
 serialized_parity();save('LOGIC_REPAIR2_COMPLETION.json',dict(status='PASS',clock=clock('logic_repair2_checkpoint'),new_choice=load(P/'CHOSEN.json'),logic_repairs=2,retired_unpooled=True))
 main()
