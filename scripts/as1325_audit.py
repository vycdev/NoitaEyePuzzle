"""Independent final replay and compact receipts for ASSIGNROUND synthetic tests."""
from as1325_run import *

def run():
 clock('audit_before');checks=[];sealed={};witnesses=[]
 for f in sorted(R.glob('SEAL_*.json')):
  for pp in read(f)['outputs']:
   path=ROOT/pp['path'];assert pin(path)==pp;sealed[path.stem]=pp
 for stage in ('PILOT','KNOWN75','CONTROLS','STAGE3'):
  f=R/(stage+'.json')
  if not f.exists():continue
  for row in read(f).get('rows',[]):
   tag=row['tag'];op=G/'outputs'/(tag+'.json');assert tag in sealed
   o=read(op);p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(p['answer_tag']+'.json'))
   assert certificate(p,a['key'],a['plaintext'],a['law'])
   cert=certificate(p,o['key'],o['plaintext'],o['law']);assert cert==row['certificate']
   assert legal(o['key'],29,law=o['law'])
   # Second direct forward simulator, independent of the borrowed encrypt.
   produced=[]
   for text in o['plaintext']:
    deck=list(o['key']['q']);out=[]
    for x in text:
     out.append(deck[p['readers'][x]])
     nxt=[]
     for r in range(29):nxt.append(deck[(o['key']['T'][x][r]+1)%29])
     deck=nxt
    produced.append(out)
   assert (produced==p['ciphertext'])==row['certificate_failure']['exact_replay']
   checks.append(dict(tag=tag,selected_output_seal=sealed[tag]['sha256'],legal=True,independent_exact_replay=produced==p['ciphertext'],certificate=cert,characters=1027))
   if stage=='PILOT':
    assert o['plaintext']==p['crib']and o['warm']['plaintext']==p['crib']
    slim=json.loads(json.dumps(o));slim.pop('plaintext');slim['warm'].pop('plaintext')
    witnesses.append(dict(tag=tag,output=sealed[tag],certificate=cert,selected_without_text=slim,plaintext_rule='All1027 supplied characters, reproduced from pinned public source and seed; no plaintext dump included.'))
 events=[json.loads(l)for l in(R/'CHILDREN.jsonl').read_text().splitlines()]
 launches=[e for e in events if e['event']=='launch'];reaps=[e for e in events if e['event']=='reap']
 assert sorted((e['pid'],e['tag'])for e in launches)==sorted((e['pid'],e['tag'])for e in reaps)
 if(R/'WORKERS.jsonl').exists():
  w=[json.loads(l)for l in(R/'WORKERS.jsonl').read_text().splitlines()];assert sorted((e['pid'],e['tag'])for e in w if e['event']=='launch')==sorted((e['pid'],e['tag'])for e in w if e['event']=='reap')
  count=0;peak=0
  for e in w:
   count+=1 if e['event']=='launch'else-1;peak=max(peak,count);assert 0<=count<=2
  assert count==0
  timing=[]
  for e in w:
   if e['event']!='reap':continue
   o=read(G/'outputs'/(e['tag']+'.json'))
   timing.append(dict(tag=e['tag'],solver_seconds=o['seconds'],launch_to_reap_seconds=e['seconds'],planned_call_budget=1200,observed_outer_excess_seconds=max(0,e['seconds']-1200),selected_at_native_seconds=o['selected_at_native_seconds'],native_seconds=o['native_seconds'],selected_by_process_seconds_upper_bound=e['seconds']-o['native_seconds']+o['selected_at_native_seconds'],certificate=o['certificate']))
  dump('BUDGET_AUDIT',dict(utc=utc(),rows=timing,interpretation='Core solver clocks start after dependency imports. Free launch-to-reap observations exceed1200s by3.8s; core clocks are1197.1–1197.7s. Every selected candidate was found before1200s and fails physical replay. No qualifying or owner-gate credit. Do not label these strictly inclusive1200s process calls.',research_rule='No reruns or tuning; failed whole-text gate stops Stage2/3.'))
 else:peak=0
 # Bytewise preservation of the original native program outside randomrow.
 base=(ROOT/'scripts/hw1321_search.cpp').read_text();now=(ROOT/'scripts/as1325_search.cpp').read_text()
 def striprow(s):
  start=s.index('vector<int> randomrow(int j){');end=s.index('\nKey randomkey()',start)
  return s[:start].replace('// Only the row prior changes; evaluator, LM, mutation rates and schedule are 1283.\n','')+s[end:]
 assert striprow(base)==striprow(now)
 frozen=G/'frozen_runner_before_diagnostic_fix.py';fp=read(R/'PROTOCOL_pilot.json')['solver'][0]
 assert pin(frozen)['sha256']==fp['sha256']
 current=(ROOT/'scripts/as1325_run.py').read_text()
 assert current.replace('assignment_correct_entries=int(sum(x==y for x,y in zip(best,true)))','assignment_correct_entries=sum(x==y for x,y in zip(best,true))').rstrip()==frozen.read_text().rstrip()
 dump('SOLVER_PRESERVATION',dict(status='PASS',frozen=fp,frozen_copy=pin(frozen),current=pin(ROOT/'scripts/as1325_run.py'),only_change='Convert post-answer assignment_correct_entries diagnostic from NumPy int64 to Python int for JSON; trim trailing blank lines for git whitespace check. All solver, smoother, assignment, annealer, seed, source, budget and selection code bytewise unchanged.',native_unchanged_outside_randomrow=True))
 dump('SELECTED_WITNESSES',dict(outputs=witnesses,scope='Selected legal keys, warm keys and counters only; plaintext regenerated from explicit whole-text input, source reservations and seeds. Exact output hashes replayable without a new search.'))
 pins=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or any(x in p.relative_to(G).parts for x in ('python','cache','tmp')):continue
  pins.append(pin(p))
 dump('BULK_MANIFEST',dict(pins=pins,bytes=sum(p['bytes']for p in pins),ignored=True,exact_regenerate_selected_path=['/usr/bin/python3 -B scripts/as1325_bootstrap.py','export PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages','generated/as1325/python/bin/python3 -B scripts/as1325_restore.py'],original_campaign=['python -B scripts/as1325_run.py stage0','python -B scripts/as1325_sources.py reserve pilot','python -B scripts/as1325_sources.py plants pilot','python -B scripts/as1325_run.py pilot','python -B scripts/as1325_resume.py'],replay='Restore pinned sources/plants and seal-identical selected outputs without new fits. Timed smoother/annealer runs are not claimed bitwise reproducible across scheduling.',dependencies='Python3.12,numpy2.5.4,scipy1.18.1,clang++; frozen1321 LMs/moves and whole-text synthetic score tables; publicWikisource sources/URLs/IDs/hashes inRESERVATIONS. Runtime tar pinned bybootstrap.',seeds='stage0 1325000; pilot 1325101+10*law_index+language_index; key seed+10^13; solver1283; stage2 planned1325201+100*law_index+10*language_index+i; null1325501+law_index.'))
 dump('AUDIT',dict(status='PASS',selected_outputs=checks,all_native_children_reaped=len(reaps),peak_numerical_workers=peak,base_native_unchanged_outside_randomrow=True,synthetic_only=True,original_sources_and_receipts_unchanged=True))
 clock('audit_checkpoint');print('AUDIT_PASS',flush=True)

if __name__=='__main__':run()
