"""Frozen admitted natural-menu puzzle runs; no fitting or menu adjustment."""
from tt1015_common import *
from tt1015_search import call
from tq1011_nulls import null904
from tq1011_campaign import crib
from tq1011_eye import class_receipt

def main():
 clock('stage5_before');stage_start=time.monotonic();f=read(R/'MENU1015.json');push=read(R/'MENU_PUSHED1015.json');assert push['pushed']and push['menu_sha256']==sha(R/'MENU1015.json')
 assert push['eye_run_sha256']==sha(R/'EYE_RUN1015.json')
 for path,h in read(R/'EYE_RUN1015.json')['scripts'].items():assert sha(ROOT/path)==h,path
 gate=read(R/'GATE_ADMISSION1015.json');authorized=gate['authorized'];old=ROOT/'results/tolerant_gate98_1011_20261104';p=old/'generated/EYE_INPUT1011.json';assert sha(p)==read(old/'EYE_INPUT_SEAL1011.json')['sha256'];ct=read(p)['ciphertext']
 assert sha(G/'engine')==f['binary_sha256'];menus={};allreal=collections.defaultdict(list)
 for a in f['arms']:
  assert sha(ROOT/a['path'])==a['sha256'];m=read(ROOT/a['path']);menus[a['id']]=m
  if a['id']in authorized:allreal[a['A']]+=m['real']
 # Prepare all four certified parents per admitted alphabet before any menu
 # call. The fresh seed stream is independent of prior1011 null parents.
 certs={};nulljobs=[]
 for j,A in enumerate([27,30]):
  if not allreal[A]:continue
  certs[A]=[]
  for i in range(4):
   nul,cert=null904(ct,1015900000+4*j+i);assert nul is not None,cert;certs[A].append(cert)
   indices=random.Random(1015910000+100*j+i).sample(range(len(allreal[A])),min(100,len(allreal[A])))
   for k in indices:nulljobs.append(dict(name=f'EYE1015_A{A}_null{i}_m{k:05d}',A=A,kind='null',ct=nul,crib=crib(allreal[A][k],A)))
 write(R/'EYE_NULL_CERTIFICATES1015.json',certs);write(G/'EYE_NULL_JOBS1015.json',nulljobs)
 write(R/'EYE_INPUT_SEAL1015.json',dict(input_sha256=sha(p),source_input_seal_sha256=sha(old/'EYE_INPUT_SEAL1011.json'),menu_sha256=sha(R/'MENU1015.json'),gate_sha256=sha(R/'GATE_ADMISSION1015.json'),null_jobs_sha256=sha(G/'EYE_NULL_JOBS1015.json'),raw_eye_reads=0,prediction='Does the unchanged gated consumer admit any complete legal text from the frozen menu?',prior_exposure='all nine published lengths/forks/83labels/nodoubles/copied spans and previous empty menus; no heldout claim'))
 charge={27:time.monotonic()-stage_start,30:time.monotonic()-stage_start};blocked=set();rows=[]
 for job in nulljobs:
  A=job['A']
  if A in blocked:continue
  if charge[A]+60>2400 or elapsed()+60+1200>12000:blocked.add(A);continue
  tick=time.monotonic();s,h=call(job['name'],A,job['ct'],job['crib'],e=1,orth=True,cap=60);row=dict(kind='null',arm=None,**s);rows.append(row);append(G/'eye_rows.jsonl',row);charge[A]+=time.monotonic()-tick
  if s['status']!='EMPTY'or not s['exhaustive']:blocked.add(A)
 write(R/'EYE_NULL_OUTPUT_SEAL1015.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],before_eye_menu=True))
 arms=[];drafts=[];candidate=False;nulldrafted=set()
 for a in f['arms']:
  aid=a['id'];A=a['A'];m=menus[aid];menu=[]
  for tag in ['real','D1','D2']:
   for i,x in enumerate(m.get(tag,[])):menu.append(dict(kind=tag,index=i,rank=len(menu)+1,entry=x))
  done=0;halt=None;startcharge=charge[A]
  if aid not in authorized:halt='NO_PASSING_OWNER_GATE'
  elif A in blocked:halt='NULL_STAGE_BLOCKED_OR_TASK_LIMIT'
  else:
   for item in menu:
    if charge[A]+60>2400:halt='40_MACHINE_MINUTE_ALPHABET_LIMIT';break
    if elapsed()+60+1200>12000:halt='180_MACHINE_MINUTE_RESEARCH_LIMIT';break
    tick=time.monotonic();known=crib(item['entry'],A);name=f'EYE1015_{aid}_r{item["rank"]:05d}'
    s,h=call(name,A,ct,known,e=1,orth=True,cap=60);row=dict(arm=aid,kind=item['kind'],index=item['index'],rank=item['rank'],entry_id=item['entry']['id'],**s);rows.append(row);append(G/'eye_rows.jsonl',row);done+=1;charge[A]+=time.monotonic()-tick
    if h:
     packets=[]
     for z in h:packets.append(dict(call=name,item=item,key=dict(w=z['w'],q=z['q']),full_bodies=[''.join(ABC[A][c]for c in b)for b in z['text']],corrected_crib=z['corrections'],paid_path_totals=z['errors'],equivalence_class=class_receipt(z,ct,known,A),reencrypted_all_nine=True))
     write(G/'EYE_CANDIDATES1015.json',packets);halt='CANDIDATE_NEEDS_FULL_BODY_REVIEW';candidate=True;break
    if done%100==0:clock('stage5_progress',arm=aid,calls=done,charged_alphabet_seconds=charge[A])
  ar=[r for r in rows if r.get('arm')==aid];arm=dict(id=aid,A=A,status=halt or'EYE_EMPTY',calls=len(ar),real_calls=sum(r['kind']=='real'for r in ar),D1_calls=sum(r['kind']=='D1'for r in ar),D2_calls=sum(r['kind']=='D2'for r in ar),keys=sum(r['hits']for r in ar),caps=sum(not r['exhaustive']for r in ar),seconds=charge[A]-startcharge,decoy_hit_entries=sum(r['kind']!='real'and bool(r['hits'])for r in ar));arm['decoy_hit_rate']=arm['decoy_hit_entries']/max(1,arm['D1_calls']+arm['D2_calls'])if arm['D1_calls']+arm['D2_calls']else None
  arms.append(arm)
  remaining=menu[done:];nr=[r for r in rows if r['kind']=='null'and r['A']==A];done_nulls={r['name']for r in nr};pending_nulls=[dict(name=j['name'],A=A,kind='null')for j in nulljobs if j['A']==A and j['name']not in done_nulls]if A not in nulldrafted else[];nulldrafted.add(A)
  null_bad=any(r['status']!='EMPTY'or not r['exhaustive']for r in nr);eligible=aid in authorized and not null_bad;ncalls=len(remaining)+len(pending_nulls)
  drafts.append(dict(id=aid,A=A,reason=halt,unsubmitted=True,gate_eligible=eligible,null_validation_failed=null_bad,eligible_remaining_calls=ncalls if eligible else 0,cap_seconds=60,e=1,orth=True,remaining_null_jobs=pending_nulls,remaining=[{k:v for k,v in x.items()if k!='entry'}for x in remaining],menu_path=a['path'],menu_sha256=a['sha256'],remaining_menu_calls=len(remaining),remaining_calls=ncalls,two_worker_hours_at_full_cap=ncalls*60/7200,two_worker_hours_at_observed_mean=ncalls*(sum(r['wall_seconds']for r in ar)/len(ar)if ar else 60)/7200))
  write(R/'EYE_RESULT1015.json',dict(arms=arms,null_calls=sum(r['kind']=='null'for r in rows),null_keys=sum(r['hits']for r in rows if r['kind']=='null'),null_caps=sum(not r['exhaustive']for r in rows if r['kind']=='null'),charged_seconds=charge))
  write(G/'REQUEST_DRAFT_1015_FULL.json',drafts);write(R/'REQUEST_DRAFT_1015.json',dict(unsubmitted=True,arms=[{k:v for k,v in d.items()if k!='remaining'}for d in drafts],bulk_path=str((G/'REQUEST_DRAFT_1015_FULL.json').relative_to(ROOT)),bulk_sha256=sha(G/'REQUEST_DRAFT_1015_FULL.json')))
  clock('stage5_arm_checkpoint',**arm)
  if candidate:break
 write(R/'EYE_OUTPUT_SEAL1015.json',dict(outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows],sealed_before_review=True));clock('stage5_checkpoint',calls=len(rows),keys=sum(r['hits']for r in rows),caps=sum(not r['exhaustive']for r in rows))
if __name__=='__main__':main()
