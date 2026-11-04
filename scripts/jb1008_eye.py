"""One frozen tolerant menu sweep per admitted alphabet; candidates stop the arm."""
import sys;sys.dont_write_bytecode=True
from jb1008_gate import checkfreeze
from jb1008_campaign import *
def main():
 clock('stage6_eye_before');f=checkfreeze();gate=read(R/'GATE_RESULT1008.json');allowed=gate['authorized'];assert allowed,'NO_GATE_NO_EYE_READ';expected='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 access=R/'EYE_ACCESS1008.json';resume='--resume-reviewed'in sys.argv
 if resume:
  assert access.exists();review=read(R/'CANDIDATE_REVIEW1008.json');assert review['all_full_bodies_inspected']and not review['readable']
  assert read(access)['freeze_sha256']==sha(R/'FREEZE1008.json')
  assert sha(G/'EYE_INPUT1008.json')==read(R/'EYE_INPUT_SEAL1008.json')['sha256']
  ct=read(G/'EYE_INPUT1008.json')['ciphertext'];arms=read(R/'EYE_RESULT1008.json')['arms'];draft=read(G/'REQUEST_DRAFT_1008_FULL.json')
 else:
  assert not access.exists(),'NO_SECOND_RAW_READ'
  write(access,dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source='data/derived/messages.json',prediction='Does this frozen tolerant natural/template menu admit a complete legal puzzle key after passing fresh controls?',already_exposed='all9body lengths/opening forks,83labels,no doubles,copied-block summaries,previous exact menu emptiness',allowed=allowed,raw_reads=1,gate_sha256=sha(R/'GATE_RESULT1008.json'),freeze_sha256=sha(R/'FREEZE1008.json')))
  raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
  data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];validate_framing(ct);assert len(set(sum(ct,[])))==83 and all(x!=y for b in ct for x,y in zip(b,b[1:]));write(G/'EYE_INPUT1008.json',dict(ciphertext=ct,source_sha256=expected));write(R/'EYE_INPUT_SEAL1008.json',dict(sha256=sha(G/'EYE_INPUT1008.json'),raw_reads=1));arms=[];draft=[]
 for j,A in enumerate([27,30]):
  if A not in allowed or any(a['A']==A for a in arms):continue
  clock('stage6_eye_arm_before',A=A);start=time.monotonic();e=next(c['e']for c in f['cells']if c['A']==A);real,decoy=menus(A);rows=[];certs=[];nulljobs=[];halt=None
  def fits():return time.monotonic()-start+60<=f['per_eye_arm_budget_seconds']and elapsed()+60+300<12000
  for i in range(4):
   nul,cert=null904(ct,1008900000+4*j+i);assert nul is not None,cert;certs.append(cert)
   indices=random.Random(1008910000+100*j+i).sample(range(len(real)),100)
   for k in indices:nulljobs.append(dict(name=f'EYE_A{A}_null{i}_m{k:04d}',kind='null',index=k,ct=nul,crib=crib(real[k],A)))
  write(R/f'EYE_NULL_CERTIFICATES1008_{A}.json',certs);write(G/f'EYE_A{A}_null_jobs.json',nulljobs)
  for job in nulljobs:
   if not fits():halt='ARM_OR_TASK_TIME_LIMIT_DURING_NULLS';break
   s,h=call(job['name'],A,job['ct'],job['crib'],e=e,orth=True,cap=60);rows.append(dict(kind='null',index=job['index'],**s))
   if s['status']!='EMPTY':halt='EYE_PARENT_NULL_NOT_EXHAUSTIVE_EMPTY';break
  seal(f'EYE_A{A}_NULLS',rows)
  menu=[dict(kind='real',index=i,entry=x)for i,x in enumerate(real)]+[dict(kind='decoy',index=i,entry=x)for i,x in enumerate(decoy)];done=0;candidate=[]
  if halt is None:
   for k,item in enumerate(menu):
    if not fits():halt='ARM_OR_TASK_TIME_LIMIT_DURING_MENU';break
    name=f'EYE_A{A}_{item["kind"]}_m{item["index"]:04d}';s,h=call(name,A,ct,crib(item['entry'],A),e=e,orth=True,cap=60);rows.append(dict(kind=item['kind'],index=item['index'],entry_id=item['entry'].get('id'),**s));done+=1
    if h:
     candidate=[dict(call=name,entry=item,full_key=dict(w=z['w'],q=z['q']),complete_text=[''.join(ABC[A][a]for a in b)for b in z['text']],corrected_crib=z['corrections'],paid_path_totals=z['errors'])for z in h];write(G/f'EYE_CANDIDATES1008_{A}.json',candidate);halt='CANDIDATE_NEEDS_FULL_BODY_REVIEW';break
  seal(f'EYE_A{A}',rows);remaining=menu[done:];draft.append(dict(A=A,e=e,reason=halt,unsubmitted=True,remaining_null_calls=len(nulljobs)-sum(x['kind']=='null'for x in rows),remaining_real=sum(x['kind']=='real'for x in remaining),remaining_decoy=sum(x['kind']=='decoy'for x in remaining),remaining_menu_ids=[x['entry'].get('id')for x in remaining],capped_menu_calls=[dict(name=x['name'],kind=x['kind'],index=x['index'])for x in rows if x['kind']!='null'and not x['exhaustive']],same_frozen_settings=True))
  arm=dict(A=A,e=e,status=halt or'EYE_EMPTY',null_calls=sum(x['kind']=='null'for x in rows),real_calls=sum(x['kind']=='real'for x in rows),decoy_calls=sum(x['kind']=='decoy'for x in rows),null_keys=sum(x['hits']for x in rows if x['kind']=='null'),real_keys=sum(x['hits']for x in rows if x['kind']=='real'),decoy_keys=sum(x['hits']for x in rows if x['kind']=='decoy'),caps=sum(not x['exhaustive']for x in rows),menu_complete=done==len(menu),wall_seconds=time.monotonic()-start,candidate_packet=str(G/f'EYE_CANDIDATES1008_{A}.json')if candidate else None)
  if arm['status']=='EYE_EMPTY'and arm['caps']:arm['status']='EYE_MENU_COMPLETE_WITH_CAPS'
  arm['decoy_hit_entries']=sum(x['kind']=='decoy'and x['hits']>0 for x in rows)
  arm['decoy_hit_rate']=arm['decoy_hit_entries']/arm['decoy_calls']if arm['decoy_calls']else None
  if A==27:arm['decoy_groups']={tag:dict(calls=sum(x['kind']=='decoy'and(lo<=x['index']<hi)for x in rows),hit_entries=sum(x['kind']=='decoy'and(lo<=x['index']<hi)and x['hits']>0 for x in rows))for tag,lo,hi in[('D1',0,1000),('D2',1000,1100)]}
  arms.append(arm);write(R/'EYE_RESULT1008.json',dict(arms=arms));write(G/'REQUEST_DRAFT_1008_FULL.json',draft);write(R/'REQUEST_DRAFT_1008.json',dict(unsubmitted=True,arms=[{k:v for k,v in x.items()if k!='remaining_menu_ids'}for x in draft],bulk_path=str((G/'REQUEST_DRAFT_1008_FULL.json').relative_to(ROOT)),bulk_sha256=sha(G/'REQUEST_DRAFT_1008_FULL.json')));clock('stage6_eye_arm_checkpoint',**arm)
  if candidate:break # root must inspect every complete text before any more work
 clock('stage6_eye_checkpoint',arms=arms)
if __name__=='__main__':main()
