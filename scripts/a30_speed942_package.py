"""Re-freeze earned engine-only replacements; drafts stay under this result directory."""
from a30_speed942_common import *
import ast

def freeze():
 eq=read(R/'ENGINE_EQUIVALENCE.json');fc=read(R/'FORECAST.json')['forecasts'];resume=read(R/'RESUME_TEST.json');ready=[];kept={}
 status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True)
 write(R/'LONGJOB_STATUS_FINAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=status,h3_requested_or_running=('a30_legal_gate936_h3'in status.lower()or'a30 h3'in status.lower()),evidence_limit='Allowed status reader and current job log only; no live request or other clone inspected'))
 requested=read(R/'LONGJOB_STATUS_FINAL.json')['h3_requested_or_running']
 for rule in RULES:
  reason=None
  if eq['rules'][rule]['label']!='PASS':reason='FAILED_CONTROL'
  elif fc[rule]['rate_speedup']<1.5:reason='LESS_THAN_1_5X'
  elif rule=='H3'and requested:reason='ALREADY_REQUESTED_936_ENGINE_FROZEN'
  if reason:kept[rule]=reason;continue
  assert next(r for r in resume['rows']if r['rule']==rule)['label']=='PASS';ready.append(rule);old=oldroot(rule);assert sha(R/f'GATE_CONFIG_{rule}.json')==sha(old/f'GATE_CONFIG_{rule}.json')
  gate=(old/f'GATE_A30_LEGAL_{rule}.md').read_text();eyename='EYE_RUN_A30_LEGAL.md'if old==OLD936 else'EYE_RUN_A30_LEGAL4.md';eye=(old/eyename).read_text();prefix='a30_legal_gate936'if old==OLD936 else'a30_legal4_939'
  gate=gate.replace(prefix,'a30_speed942').replace(eyename,f'EYE_RUN_A30_LEGAL_{rule}_R2.md').replace(f'REQUEST_DRAFT_{rule}.json',f'REQUEST_DRAFT_{rule}_R2.json')
  eye=eye.replace(prefix,'a30_speed942')
  header=f'''# Step942 R2 engine-only replacement for {rule}

R2_READY. The protocol below retains the original acceptance, framing, source
books/hashes, seeds, null types, all8output sealing, owner success rule and44h
cap. GATE_CONFIG_{rule}.json is byte-identical to its {936 if old==OLD936 else 939}original.
Only the engine/runtime paths and pins are replaced. The old forecast in the
original protocol is historical; FORECAST.json gives R2's extrapolation
{fc[rule]['gate8_two_worker_hours']:.6f}h gate and {fc[rule]['eye_proxy_hours']:.6f}h Eye proxy.
ENGINE_EQUIVALENCE.json certifies384-tuples, three injected faults,16random
full-width controls and all already-graded pilot accepted keys/texts.
Search counts retain the original nominal rank space; proved-illegal subtrees
are counted exactly, and every legal nominal key is retained. Legal H3 action
signatures are expanded into every original stable-order keyword, not sampled.
No gate case was generated or graded in942. No request was submitted.
Own-child kill/resume receipts are RESUME_TEST.json. Engine source and copied
runtime/collector pins are in PACKAGE_FREEZE_{rule}_R2.json.
The runtime's verify() reads PACKAGE_FREEZE_{rule}.json, an identical alias
provided for the copied checkpoint contract; no old package is modified.

---

'''
  (R/f'GATE_A30_LEGAL_{rule}_R2.md').write_text(header+gate)
  (R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md').write_text(header+eye)
 # Freeze all code after tests; package hashes do not include other package hashes.
 names=['ENGINE_EQUIVALENCE.json','ENGINE_SELECTION.json','GATE_BOOKS.json','LEGAL.md','LEGAL4.md','MAP_COORDINATES.json','SOURCE_PREFLIGHT_ADDENDUM.md','SPEED_AND_PILOT_ADDENDUM.md','RUNTIME_PORT.json','RESUME_TEST.json','RUNTIME_CHECKS.json','HELPER_BUILDS.json']
 for rule in ready:
  files=sorted((ROOT/'scripts').glob('a30_speed942*'))+[R/n for n in names]+[R/f'GATE_CONFIG_{rule}.json',R/f'GATE_A30_LEGAL_{rule}_R2.md',R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md']
  package=dict(rule=rule,step=942,R2=True,files={str(p.relative_to(ROOT)):sha(p)for p in files if p.is_file()},original_config_sha256=sha(oldroot(rule)/f'GATE_CONFIG_{rule}.json'),original_package_sha256=sha(oldroot(rule)/f'PACKAGE_FREEZE_{rule}.json'),engine_equivalence_sha256=sha(R/'ENGINE_EQUIVALENCE.json'),build_flags=['clang++','-O3','-std=c++17','-dynamiclib'],gate_generated=False,request_submitted=False)
  write(R/f'PACKAGE_FREEZE_{rule}_R2.json',package);write(R/f'PACKAGE_FREEZE_{rule}.json',package)
  req=read(oldroot(rule)/f'REQUEST_DRAFT_{rule}.json');req.update(name=f'a30_speed942_{rule.lower()}',job=f'a30_speed942_{rule.lower()}',step=942,command=[sys.executable,'-B','scripts/a30_speed942_longjob.py','--rule',rule,'--mode','all','--resume'],package=f'results/a30_speed_20261102/PACKAGE_FREEZE_{rule}_R2.json',package_sha256=sha(R/f'PACKAGE_FREEZE_{rule}_R2.json'),forecast_hours=fc[rule]['gate8_two_worker_hours'],draft_only=True,submitted=False,status='DRAFT_NOT_SUBMITTED',queue_after=['small_key_gate']+[f'a30_speed942_{r.lower()}'for r in read(R/'QUEUE_R2.json')['recommended_A30_gate_order'][:read(R/'QUEUE_R2.json')['recommended_A30_gate_order'].index(rule)]])
  if'commands'in req:req['commands']=[f'{sys.executable} -B scripts/a30_speed942_longjob.py --rule {rule} --mode {mode}'for mode in ['prepare','run','collect']]
  write(R/f'REQUEST_DRAFT_{rule}_R2.json',req)
 write(R/'PACKAGES.json',dict(ready_rules=ready,old_package_kept=kept,h3_requested_or_running=requested,gate_cases_generated=False,submitted=False,per_rule={r:'R2_READY'if r in ready else'OLD_PACKAGE_KEPT'for r in RULES}))
if __name__=='__main__':stage('stage4_packages',freeze)
