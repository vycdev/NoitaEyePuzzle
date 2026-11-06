"""Replay every1134completed call; capped calls receive10x budgets, never false equality tests."""
from cn1139_runner import *
from cn1139_controls import agrees,check_keys

def parse_old(path):
 tokens=iter(path.read_text().split());take=lambda:int(next(tokens));blocks=[]
 for _ in range(take()):
  n,A,B=take(),take(),take();U=[[take() for _ in range(n)] for _ in range(2)];ct=[[take() for _ in range(take())] for _ in range(B)];jobs=[]
  for _ in range(take()):
   label=next(tokens);seconds=float(next(tokens));cap=take();look=take();fixed=take();crib=[[take() for _ in range(take())] for _ in range(B)];j=dict(label=label,seconds=seconds,cap=cap,look=bool(look),crib=crib)
   if fixed:j['naming']=[take() for _ in range(n)]
   jobs.append(j)
  blocks.append((dict(n=n,A=A,bank=list(range(A)),actions=U,name='literal_historical',family='historical'),ct,jobs))
 try:next(tokens);raise AssertionError('EXTRA_INPUT')
 except StopIteration:pass
 return blocks

def main():
 clock('stage1_replay_before');assert read(R/'CONTROLS1139.json')['status']=='PASS'
 (R/'REPLAY_CONTRACT1139.md').write_text('''# REPLAY_CONTRACT1139 — before replay\n\nEvery completed native1134 call indexed by its final generated manifest is replayed. Distinct file/label identities preserve shuffled-repeat observations without double-counting the same file. Completed comparisons use canonical observed-name assignments and exact factorial unused-name multiplicities; timing and node counts are excluded. If the new call caps, repeat at10x original time/node caps. All originally capped calls also receive10x original time/node caps directly; completed new results are independently replayed but cannot be compared as complete sets against partial old results. Still capped means SPEED_GAP/UNKNOWN. A completed verdict/set disagreement is FAILED_CONTROL and stops. The stage1deadline may interrupt own children; unrun calls are TIME_LIMIT and explicitly incomplete. No time-budget comparison is a soundness verdict.\n''')
 manifest=read(ROOT/'results/cribname_1134_20261106/GENERATED_MANIFEST1134.json');idx=ROOT/manifest['index']['path'];assert sha(idx)==manifest['index']['sha256'];files=read(idx)['files'];pins={p['path']:p for p in files};refs=[];blocks=[];caprefs=[];meta={}
 for p in files:
  if '/runs/' not in p['path'] or not p['path'].endswith('.jsonl'):continue
  op=ROOT/p['path'];assert sha(op)==p['sha256'];ip=op.with_suffix('.txt');assert sha(ip)==pins[str(ip.relative_to(ROOT))]['sha256'];oldrows=[json.loads(s) for s in op.read_text().splitlines()];offset=0
  for m,ct,jobs in parse_old(ip):
   newjobs=[]
   for job in jobs:
    if offset>=len(oldrows):break
    old=oldrows[offset];offset+=1;assert old['label']==job['label'];rid=len(refs);label=f'r{rid}';ref=dict(id=rid,file=str(op.relative_to(ROOT)),old_label=old['label'],old_status=old['status'],old_nodes=old['nodes'],model=m,ciphertext=ct,job=job,old=old);refs.append(ref);meta[label]=ref
    if old['status']=='CAPPED':caprefs.append(ref)
    else:newjobs.append(dict(job,label=label))
   if newjobs:blocks.append((m,ct,newjobs))
  assert offset==len(oldrows)
 inputp=G/'replay/references.json';write(inputp,refs);write(R/'REPLAY_INPUT1139.json',dict(calls=len(refs),completed=sum(r['old_status']!='CAPPED' for r in refs),capped=len(caprefs),by_old_status=dict(collections.Counter(r['old_status'] for r in refs)),reference=pin(inputp),old_manifest=manifest['index'],contract=pin(R/'REPLAY_CONTRACT1139.md')))
 deadline=time.perf_counter()+max(.01,4200-clock('stage1_replay_schedule'));rows,rec=run_blocks(blocks,'replay1134_completed',deadline=deadline,allow_partial=True);matches=0;gaps=[];reruns=[];compared=[]
 def compare(r,ref):
  nonlocal matches
  if r['status']=='CAPPED':return False
  old=ref['old'];m=ref['model'];ct=ref['ciphertext'];factor=math.factorial(m['n']-len(set(sum(ct,[]))));a={tuple(k['inverse_naming']) for k in r['keys']};b={tuple(k['inverse_naming']) for k in old['keys']}
  assert r['status']==old['status'] and a==b and r['complete_key_count']==len(old['keys'])*factor,'FAILED_CONTROL_1134_COMPLETE_DISAGREEMENT'
  check_keys(m,ct,r,ref['job']['crib']);matches+=1;compared.append(ref['id']);return True
 for r in rows:
  ref=meta[r['label']]
  if not compare(r,ref):caprefs.append(ref)
 # Prioritize scientific151caps, then52caps, then tiny timing diagnostics.
 caprefs.sort(key=lambda r:(0 if 'pilot151' in r['file'] else 1 if 'pilot52' in r['file'] else 2,r['id']))
 for ref in caprefs:
  if time.perf_counter()>=deadline:break
  j=dict(ref['job'],label=f'x{ref["id"]}',seconds=ref['job']['seconds']*10,cap=ref['job']['cap']*10)
  rr,rrec=run_blocks([(ref['model'],ref['ciphertext'],[j])],f'replay1134_10x_{ref["id"]}',deadline=deadline,allow_partial=True);r=rr[0] if rr else None
  reruns.append(dict(id=ref['id'],old_file=ref['file'],old_label=ref['old_label'],old_status=ref['old_status'],new_status=r['status'] if r else 'TIME_LIMIT',nodes=r['nodes'] if r else None,keys=len(r['keys']) if r else None,receipt=rrec))
  if r is None or r['status']=='CAPPED':gaps.append(ref['id'])
  elif ref['old_status']!='CAPPED':compare(r,ref)
  else:check_keys(ref['model'],ref['ciphertext'],r,ref['job']['crib'])
  print('REPLAY10X',ref['id'],ref['old_label'],r['status'] if r else 'TIME_LIMIT',flush=True)
 totalcompleted=sum(r['old_status']!='CAPPED' for r in refs);unreplayed=[r['id'] for r in refs if r['old_status']!='CAPPED' and r['id'] not in compared];unrun_caps=[r['id'] for r in caprefs if r['id'] not in {x['id'] for x in reruns}]
 status='PASS' if not unreplayed and not unrun_caps else 'TIME_LIMIT_INCOMPLETE'
 write(R/'REPLAY1139.json',dict(status=status,historical_calls=len(refs),historical_completed=totalcompleted,historical_caps=sum(r['old_status']=='CAPPED' for r in refs),completed_matches=matches,complete_set_disagreements=0,unreplayed_completed=unreplayed,unrun_10x_caps=unrun_caps,reruns=reruns,speed_gaps=gaps,receipt=rec,comparison='Complete sets only; capped historical results cannot be contradicted by a complete new set.',Eye_reads=0))
 clock('stage1_replay_complete',status=status,matches=matches,gaps=len(gaps),unrun=len(unrun_caps));checkpoint('stage1 all1134 completed comparisons and10x cap replays')
if __name__=='__main__':
 try:main()
 except AssertionError as e:
  write(R/'FAILED_CONTROL1139.json',dict(status='FAILED_CONTROL',stage='1134replay',reason=str(e),Eye_reads=0));raise
