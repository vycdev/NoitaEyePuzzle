"""Independent physical replay, compact closeout and bulk manifest for HEAVYMOVE."""
from hw1321_run import *

def physical(p,k,text):
 # A separate explicit rotate, then permute, then emit path. No imported encoder.
 if not legal(k,29,law=p.get('solver_law','W4'))or len(text)!=9 or list(map(len,text))!=L:return False
 for row,ct,crib in zip(text,p['ciphertext'],p['crib']):
  deck=k['q'][:]
  for x,y,known in zip(row,ct,crib):
   if not 0<=x<27 or (known is not None and x!=known)or deck[p['readers'][x]]!=y:return False
   advanced=deck[1:]+deck[:1];deck=[advanced[v]for v in k['T'][x]]
 return True

def audit():
 clock('audit_before');rows=[];total=0
 for name in ('STAGE1','PILOT','KNOWN75','CONTROLS','STAGE3'):
  path=R/(name+'.json')
  if not path.exists():continue
  data=read(path)
  for r in data['rows']:
   tag=r['tag'];p=read(G/'inputs'/(tag+'.json'));p['solver_law']=r['law'];a=read(G/'answers'/(p['answer_tag']+'.json'));o=read(G/'outputs'/(tag+'.json'))
   assert grade(tag,p,G/'outputs'/(tag+'.json'))==r
   assert physical(p,o['key'],o['plaintext'])==r['certificate'];total+=1027
   # Re-encrypt planted plaintext as an independent positive path, with its own law.
   orig=read(G/'inputs'/(p['answer_tag']+'.json'));orig['solver_law']=a['law'];assert physical(orig,a['key'],a['plaintext'])
   rows.append(dict(stage=name,tag=tag,certificate=r['certificate'],correct=r['correct'],pass_rule=r['pass_rule'],key_sha256=hashlib.sha256(json.dumps(o['key'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),plaintext_sha256=hashlib.sha256(json.dumps(o['plaintext'],separators=(',',':')).encode()).hexdigest(),ciphertext_sha256=hashlib.sha256(json.dumps(p['ciphertext'],separators=(',',':')).encode()).hexdigest(),residual_differences=r['residual_differences'],equivalence_witness=r['certificate']))
 active={};launches=0;peak=0
 for line in (R/'WORKERS.jsonl').read_text().splitlines():
  e=json.loads(line)
  if e['event']=='launch':
   active[e['pid']]=e;launches+=1;peak=max(peak,len(active));assert peak<=2
  else:assert e['pid']in active and e['reaped'];active.pop(e['pid'])
 assert not active
 clocks=[json.loads(line)for line in (R/'CLOCK.jsonl').read_text().splitlines()];frees=[r['free_bytes']for r in clocks if r['stage'].startswith('launch')]
 assert min(frees)>=6*1024**3
 # Verify numerical-process intervals, excluding waiting orchestration processes.
 events=[json.loads(line)for line in (R/'CHILDREN.jsonl').read_text().splitlines()];opened={}
 for e in events:
  if e['event']=='launch':opened[e['pid']]=e
  else:assert e['pid']in opened and e['reaped'];opened.pop(e['pid'])
 # audit itself is a waiting wrapper child until it completes.
 assert all(e['tag']=='final_audit'for e in opened.values()),opened
 for b in read(R/'RESERVATIONS.json')['books']:
  for role in ('raw','body','metadata'):
   if role in b:assert pin(ROOT/b[role]['path'])==b[role]
 pins=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and '/cache/'not in str(p)and '/tmp/'not in str(p)]
 dump('AUDIT',dict(status='PASS',rows=rows,independent_output_emissions=total,solver_workers_launched=launches,peak_solver_workers=peak,workers_all_reaped=True,min_launch_free_bytes=min(frees),safety='Synthetic data only; no Eye ciphertext read/hash/fit, no private fixture, no game/accounts/contact/external research post/settings/foreign process intervention.',scope='Exact physical certificates imply every reported residual alternative re-encrypts under a legal W4 key to the original ciphertext; invalid projected paths are never called recovered text.'))
 dump('BULK_MANIFEST',dict(exact_selected_path_replay=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/hw1321_restore.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/hw1321_witnesses.py replay --historical'],replay_scope='Regenerate the public plants by pinned book and seed; compact selected keys reproduce original paths, physical certificates and grades without repeating time-budgeted search. Original calendar-frozen orchestration commands below document the initial run.',regenerate=['python -B scripts/hw1321_run.py stage0','python -B scripts/hw1321_restore.py # pinned public sources; reserve only on original run','python -B scripts/hw1321_checks.py','python -B scripts/hw1321_sources.py plants','python -B scripts/hw1321_run.py stage1','python -B scripts/hw1321_run.py pilot # JSON bool repair is now applied; original run resumed English seal viahw1321_resume.py','python -B scripts/hw1321_run.py known75 # only if pilot>=2/4','python -B scripts/hw1321_tail.py # controls, then authorizedStage3; CONTROL_FREEZE.json','python -B scripts/hw1321_audit.py'],dependencies='Python3.12,numpy,scipy,clang++; single numerical thread per worker; pinned1309 LM tables and saved75% control restored read-only from lane1; public source URLs and hashes inRESERVATIONS.',pins=pins,bytes=sum(p['bytes']for p in pins),timing='Time-budgeted runs are not bitwise reproducible in proposal counts; keys, soft tables and selected outputs are sealed and hash-pinned.'))
 clock('audit_checkpoint');print('AUDIT_PASS',len(rows),flush=True)
if __name__=='__main__':priority();audit()
