import sys;sys.dont_write_bytecode=True
"""Frozen nulls-first opening menus, with an append-only completed-call journal."""
from hy1019_develop import *

def build_nulls(A):
 from hy1019_eye_nulls import generate
 f=read(R/'EYE_RUN1019.json');path=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json';assert sha(path)==f['packet_sha256'];parent=read(path)['ciphertext'];j=int(A==30);certs=[]
 for i in range(4):
  null,cert=generate(parent,1019900000+4*j+i,'947'if A==27 else'942');assert cert['label']=='NULL_CERTIFIED';p=G/f'eye_A{A}_null{i}.json';assert not p.exists();write(p,dict(ciphertext=null,certificate=cert));certs.append(dict(path=str(p),sha256=sha(p),seed=1019900000+4*j+i))
 write(R/f'EYE_NULL_SEAL_A{A}.json',dict(certificates=certs,before_conditioning_parent_read=True,scope='Builder reads parent only to preserve openings and isomorphs. No solver/menu conditioning occurs before all four certificates sealed.'))

def run(A,additional_seconds=None):
 clock('eye_before_stage',A=A);assert read(R/f'GATE_A{A}.json')['verdict']=='PASS';h=read(R/'HYBRID1019.json');assert all(sha(ROOT/'scripts'/name)==v for name,v in h['implementation'].items());f=read(R/'EYE_RUN1019.json');C=f['cap'];old=read(R/'EYE_ACCOUNTING1019.json')if(R/'EYE_ACCOUNTING1019.json').exists()else dict(seconds=0);remaining=2100-old['seconds']if additional_seconds is None else additional_seconds;assert remaining>=0
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();deadline=min(time.monotonic()+remaining,time.monotonic()+11400-elapsed);start=time.monotonic();saved=G/f'EYE_CALLS_A{A}.json';records=read(saved)if saved.exists()else[];done={r['name']:r for r in records};positions=[];sums=[];prior=read(R/f'EYE_A{A}.json')if(R/f'EYE_A{A}.json').exists()else{};alerts=prior.get('alerts',[]);newcalls=0;conditioned=prior.get('packet_read_for_conditioning',False)
 if time.monotonic()+C+30>deadline:
  if not prior:write(R/f'EYE_A{A}.json',dict(A=A,status='NOT_STARTED_TIME',calls=0,parent_calls=0,null_calls=0,keys=0,caps=0,positions=[],packet_read_for_conditioning=False))
  return
 sealpath=R/f'EYE_NULL_SEAL_A{A}.json'
 if not sealpath.exists():build_nulls(A)
 for cert in read(sealpath)['certificates']:assert sha(cert['path'])==cert['sha256']and read(cert['path'])['certificate']['label']=='NULL_CERTIFIED'
 # Conditioning reads start only after all four independent builder certificates.
 parent=read(ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json')['ciphertext'];conditioned=True;menu=read(PG/f'EYE_MENU_A{A}.json');entries=[dict(**e,menu_kind='real')for e in menu['real']if e['eligible']]+[dict(**e,menu_kind='D1')for e in menu['D1']];blocked=bool(alerts)or any(r['keys']and r['kind']!='parent'for r in records)
 with Batch(A)as b:
  for kind in['null0','null1','null2','null3','parent']:
   if blocked:positions.append(dict(kind=kind,status='NOT_RUN_PREREQUISITE',next_index=0,total=len(entries)));continue
   ct=parent if kind=='parent'else read(G/f'eye_A{A}_{kind}.json')['ciphertext'];next_index=0;status='COMPLETE_NO_KEY'
   for index,e in enumerate(entries):
    name=f'eye_A{A}_{kind}_{index:05d}'
    if name in done:next_index=index+1;continue
    if time.monotonic()+C+30>deadline:status='INCOMPLETE_TIME';blocked=True;next_index=index;break
    assert not(G/f'inputs/{name}_anneal.in').exists(),'Interrupted unjournaled entry requires explicit UNKNOWN receipt; never retry it.'
    cr=[[ALPH[A].index(c)for c in s]for s in e['prefixes']];assert list(map(len,cr))==OPEN;p=default(ct,cr,A,cap=C,limit=1);p['seed']=1019600000+10000*(A==30)+index;hs,ss,first=portfolio(b,name,p,f['portfolio'],C);sums+=ss
    write(G/f'EYE_SEAL_{name}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in ss],before_evaluator_comparison=True))
    r=dict(name=name,A=A,kind=kind,entry=index,entry_kind=e['menu_kind'],keys=len(hs),caps=sum(s['status']=='UNKNOWN'for s in ss),status='KEY'if hs else'EMPTY'if ss[-1]['status']=='EMPTY'else'UNRESOLVED_NO_TEXT',seconds=sum(s['wall_seconds']for s in ss),stage_calls=[s['name']for s in ss]);records.append(r);done[name]=r;newcalls+=1;next_index=index+1;write(saved,records)
    if hs:
     text=verify(hs[0],p);assert text is not None
     if kind!='parent':status='NULL_KEY';blocked=True;break
     score=None
     if A==27:
      from hy1019_v3 import features,independent_features
      score=features(text);ind=independent_features(text)
      for k in score:assert score[k]==ind[k]if isinstance(score[k],bool)else abs(score[k]-ind[k])<1e-7
     alert=dict(A=A,entry=index,entry_id=e.get('id'),entry_kind=e['menu_kind'],witness=hs[0],text=[''.join(ALPH[A][a]for a in row)for row in text],v3=score,physical_reencryption=True,protocol_commit=read(R/'PUBLISHED1019.json')['commit'],rule='A4 reader/complement rotations; emit then advance and update; reset each body');alerts.append(alert);write(R/f'EYE_WITNESS_A{A}.json',alert);print('EYE KEY '+canon(alert),flush=True);status='PARENT_KEY';blocked=True;break
    # A capped entry emits no text and remains UNKNOWN. Continue untouched
    # entries; only a key or an unfinished menu blocks the parent menu.
   if status=='COMPLETE_NO_KEY'and any(r['kind']==kind and r['status']=='UNRESOLVED_NO_TEXT'for r in records):status='COMPLETE_NO_KEY_WITH_UNRESOLVED'
   positions.append(dict(kind=kind,status=status,next_index=next_index,total=len(entries)))
 # Full immutable output references stay ignored; the committed receipt is small.
 full=G/f'EYE_OUTPUT_SEAL_A{A}.json';oldrefs=read(full)['outputs']if full.exists()else[];write(full,dict(outputs=oldrefs+[dict(name=s['name'],sha256=s['output_sha256'])for s in sums]));write(R/f'EYE_OUTPUT_SEAL_A{A}.json',dict(seal_path=str(full),sha256=sha(full),calls=len(oldrefs)+len(sums)))
 write(R/f'EYE_A{A}.json',dict(A=A,status=positions[-1]['status'],calls=len(records),new_calls=newcalls,parent_calls=sum(r['kind']=='parent'for r in records),null_calls=sum(r['kind']!='parent'for r in records),keys=sum(r['keys']for r in records),caps=sum(r['caps']for r in records),positions=positions,alerts=alerts,calls_path=str(saved),calls_sha256=sha(saved),packet_read_for_conditioning=conditioned))
 write(R/'EYE_ACCOUNTING1019.json',dict(seconds=old['seconds']+time.monotonic()-start,last_allocation_seconds=remaining,additional_long_job_allocation=additional_seconds is not None));clock('eye_stage_complete',A=A,new_calls=newcalls,alerts=len(alerts))
if __name__=='__main__':run(int(sys.argv[1]))
