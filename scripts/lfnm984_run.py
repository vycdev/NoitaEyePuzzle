"""Frozen menu consumer. Engine search semantics are unchanged from step981."""
from lfnm984_common import *
from lfnm984_search import call
from lfnm984_physical import replay
from lfnm984_nulls import null904
def hits(name):return[json.loads(s)for s in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
def grid(stage,jobs,budget):
 start=used();rows=[];m=menus();shape=read(R/'FREEZE984.json')['shape']
 # Resume only byte-identical sealed call inputs; no second fit or extended cap.
 previous={s['name']:s for s in map(json.loads,(G/'calls.jsonl').read_text().splitlines())}if(G/'calls.jsonl').exists()else{}
 for tag,packet,kind in jobs:
  ct=packet['ciphertext']
  for index in packet['menu_indices']:
   name=f'{tag}_m{index:04d}';entry=m[kind][index]
   if name in previous:s=previous[name]
   else:
    check_new(60,gate=True);assert used()-start+61<budget,'stage machine budget cannot cover next full cap'
    s,h=call(name,ct,crib(entry,shape),60)
    for witness in h:replay(witness['w'],witness['q'],witness['text'],ct)
   rows.append(dict(tag=tag,menu_kind=kind,menu_index=index,**s))
   if len(rows)%25==0:clock(stage+'_progress',completed=len(rows),stage_machine_seconds=used()-start)
 write(R/(stage+'_OUTPUT_SEAL984.json'),dict(outputs={s['name']:s['output_sha256']for s in rows},sealed_before_grading=True));write(R/(stage+'_CALL_INDEX984.json'),[dict(name=s['name'],tag=s['tag'],menu_kind=s['menu_kind'],menu_index=s['menu_index'])for s in rows])
 clock(stage+'_sealed_checkpoint',calls=len(rows),seconds=used()-start);return rows
def gate():
 clock('stage3_before');assert(R/'FREEZE_PUSHED984.json').exists();f=read(R/'FREEZE984.json');jobs=[]
 for i in range(4):
  jobs.append((f'gate_p{i}',read(G/'inputs'/f'gate_{i}.json'),'A27_real'))
  for j in range(2):jobs.append((f'gate_n{i}_{j}',read(G/'inputs'/f'gate_null_{i}_{j}.json'),'A27_real'))
 rows=grid('GATE',jobs,6600);grades=[]
 for i in range(4):
  ans=read(G/'answers'/f'gate_{i}.json');plant=[s for s in rows if s['tag']==f'gate_p{i}'];null=[s for s in rows if s['tag'].startswith(f'gate_n{i}_')]
  right=next(s for s in plant if s['menu_index']==ans['hidden_index']);wrong=[s for s in plant if s['menu_index']!=ans['hidden_index']]
  hh=sorted(hits(right['name']),key=lambda h:(h['w'],h['q']));correct=[]
  for h in hh:
   replay(h['w'],h['q'],h['text'],read(G/'inputs'/f'gate_{i}.json')['ciphertext']);correct.append(sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y)))
  # A single exhaustive witness with no unused names proves a unique full key
  # under this crib. That case requires exact plaintext, as owner rule states.
  unique=right['exhaustive']and len(hh)==1 and hh[0]['unseen']==0
  recovered=bool(hh)and right['exhaustive']and correct[0]>=1007 and(not unique or correct[0]==1027)
  clean=all(s['status']=='EMPTY'for s in wrong+null)
  grades.append(dict(plant=i,book=ans['book'],hidden_index=ans['hidden_index'],correct=correct,characters=1027,unique_key=unique,keys=right['hits'],status=right['status'],wrong_keys=sum(s['hits']for s in wrong),null_keys=sum(s['hits']for s in null),caps=sum(not s['exhaustive']for s in plant+null),recovery=recovered and clean,residual_equivalence_certified=bool(hh)and all(c==1027 or replay(h['w'],h['q'],h['text'],read(G/'inputs'/f'gate_{i}.json')['ciphertext'])==1027 for c,h in zip(correct,hh))))
 passed=sum(r['recovery']for r in grades)>=3 and all(r['wrong_keys']==r['null_keys']==r['caps']==0 for r in grades)
 write(R/'GATE984_RESULT.json',dict(passed=passed,recoveries=sum(r['recovery']for r in grades),rows=grades,calls=len(rows),control_keys=sum(r['wrong_keys']+r['null_keys']for r in grades),caps=sum(r['caps']for r in grades),sealed_before_grading=True));clock('stage3_graded_checkpoint',passed=passed)
def eye():
 clock('stage4_before');check_new(gate=True);assert read(R/'GATE984_RESULT.json')['passed'];assert(R/'FREEZE_PUSHED984.json').exists()
 f=read(R/'FREEZE984.json');forecast=read(R/'STAGE4_PRICE.json')['estimated_machine_seconds']
 if elapsed()+forecast+300>=11100 or used()+forecast+300>=18000:
  write(R/'REQUEST_DRAFT_984.json',dict(submitted=False,destination='lane3',reason='Frozen complete Eye grid forecast does not fit remaining3:05 start window or total budget',estimated_machine_seconds=forecast,real_entries=2000,decoy_entries=200,null_calls=2000,freeze_sha256=sha(R/'FREEZE984.json')));return
 p=Path(read(R/'PINS984.json')['packet_hash_only']['path']);assert sha(p)==read(R/'PINS984.json')['packet_hash_only']['sha256'];ct=read(p)['ciphertext'];validate_framing(ct)
 write(R/'EYE_ACCESS984.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_passed=True,packet_sha256=sha(p),freeze_push=read(R/'FREEZE_PUSHED984.json')))
 jobs=[];certs=[]
 for i in range(4):
  nul,cert=null904(ct,984900000+i);assert nul is not None,cert;certs.append(cert)
  packet=dict(ciphertext=nul,menu_indices=sorted(random.Random(984910000+i).sample(range(2000),500)))
  write(G/'inputs'/f'eye_null_{i}.json',packet);jobs.append((f'eye_n{i}',packet,'A27_real'))
 write(R/'EYE_NULL_CERTIFICATES984.json',certs)
 nullrows=grid('EYE_NULL',jobs,6600)
 remaining=6600-sum(s['wall_seconds']for s in nullrows)
 packet=dict(ciphertext=ct,menu_indices=list(range(2000)));write(G/'inputs'/'eye_parent.json',dict(ciphertext=ct))
 rows=grid('EYE',[('eye_real',packet,'A27_real'),('eye_decoy',dict(ciphertext=ct,menu_indices=list(range(200))),'A27_decoy')],remaining)
 realkeys=sum(s['hits']for s in rows if s['tag']=='eye_real');decoykeys=sum(s['hits']for s in rows if s['tag']=='eye_decoy');nullkeys=sum(s['hits']for s in nullrows);caps=sum(not s['exhaustive']for s in rows+nullrows)
 label='EYE_LOOSE'if decoykeys or nullkeys else'EYE_PARTIAL'if caps else'EYE_CANDIDATE'if realkeys else'EYE_EMPTY'
 witnesses=[]
 for s in rows:
  for h in hits(s['name']):
   replay(h['w'],h['q'],h['text'],ct);witnesses.append(dict(call=s['name'],text=[''.join(ABC[a]for a in b)for b in h['text']]))
 if witnesses:write(R/'EYE_WITNESSES984.json',witnesses)
 write(R/'EYE984_RESULT.json',dict(label=label,real_entries=2000,decoy_entries=200,null_entries=len(nullrows),real_keys=realkeys,decoy_keys=decoykeys,null_keys=nullkeys,caps=caps,readable='REQUIRES_IMMEDIATE_TEXT_REVIEW'if witnesses else False));clock('stage4_checkpoint',label=label)
if __name__=='__main__':eye()if'--eye'in sys.argv else gate()
