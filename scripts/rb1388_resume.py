"""Resume the same BANKREBUILD budgets with persistent single-slot case leases.

Existing frozen restarts are reused, never rerun. An interrupted probe is
charged for its full observed lifetime, and only its remaining allowance runs.
"""
from rb1388_pipeline import *

def prior_probe(tag):
 events=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()];launched={};total=0.;cut=dt.datetime.fromisoformat(read(R/'CONTROLLER_MIGRATION_CLOSED.json')['utc'])
 for x in events:
  if not x.get('tag','').startswith(tag+'_PROBE'):continue
  if x.get('event')=='launch':launched[x['pid']]=x
  elif x.get('event')=='reap' and x['pid'] in launched:total+=x['seconds'];del launched[x['pid']]
 for x in launched.values():total+=(cut-dt.datetime.fromisoformat(x['utc'])).total_seconds()
 # Intersect every completed sound probe snapshot; incomplete output is retained
 # for audit but is not used as a domain/pruning certificate.
 seals=[read(p) for p in sorted(R.glob('SEAL_'+tag+'_PROBE*.json'))];bb=None;dd=None
 for ss in seals:
  op=ROOT/ss['output']['path'];bp=Path(str(op)+'.bank');dp=Path(str(op)+'.domains')
  if not bp.exists() or not dp.exists():continue
  b=[set(v) for v in bankread(bp)];d=load_dom(dp)
  if bb is None:bb=b;dd=d
  else:
   for k,z in enumerate(b):bb[k].intersection_update(z)
   dd &= d
 if bb is None:return None,None,total
 bp=G/'banks'/(tag+'_CONT_PRIOR.bank');dp=G/'outputs'/(tag+'_CONT_PRIOR.domains');bankwrite(bp,[sorted(v) for v in bb],29);dd.tofile(dp)
 checkpoint('PROBE_CONTINUATION_'+tag,charged_prior_worker_seconds=total,interrupted_calls=list(launched.values()),completed_snapshots=len(seals),remaining_worker_seconds=max(0,1200-total),bank=pin(bp),domains=pin(dp),method='Only completed snapshots used; all interrupted lifetime charged against same1200worker-second allowance')
 return bp,dp,total

def contcase(tag):
 assert os.environ.get('RB1388_TOKEN_HELD')=='1';os.environ['RB1388_CASE']='1';beg=clock('CONT_CASE_'+tag);p=read(G/'inputs'/(tag+'.json'));base=G/'banks'/(tag+'_d2_deg.bank');source=serialize(p,tag+'_CONT_SOURCE',1200,base)
 rp=R/('REPAIR_'+tag+'.json')
 if rp.exists():
  rr=read(rp);bp=ROOT/rr['bank']['path'] if rr.get('bank') else base
 else:
  old=R/('SEAL_'+tag+'_ROOT.json')
  if old.exists():root=read(old)
  else:
   t=tag+'_CONT_ROOT';ip=serialize(p,t,60,base);x=calls([dict(tag=t,input=ip,cap=60,args=['--probe','-1','-'])])[0];root=compact_native(x['op'])
  bp,rr=repair(tag,p,base,source,root)
  if rr['status']=='NOT_NEEDED':checkpoint('REPAIR_'+tag,**rr)
 if rr.get('root_status')=='UNSAT' and len(rr.get('single_sweep',[]))<27:
  checkpoint('CASE_'+tag,status='INCOMPLETE_TIME_LIMIT',blocker='Full27-letter repair sweep cannot fit remaining stage time',repair=rr,final_bank=pin(bp));return
 priorbank,priordom,spent=prior_probe(tag)
 if priorbank is not None:bp=priorbank
 allowance=max(0,1198-spent)
 if tag=='gate_null':
  # Banks are finished. Release this case's inherited reservation so the two
  # frozen parity probes can share both numerical slots when available.
  identities={(q.stat().st_dev,q.stat().st_ino) for q in (G/'tmp/worker0.lock',G/'tmp/worker1.lock')}
  released=[]
  for fd in range(3,256):
   try:ss=os.fstat(fd)
   except OSError:continue
   if (ss.st_dev,ss.st_ino) in identities:os.close(fd);released.append(fd)
  assert released,'MISSING_INHERITED_OWN_LEASE'
  os.environ.pop('RB1388_TOKEN_HELD',None);os.environ.pop('RB1388_CASE',None)
  event('SCHEDULING',action='RELEASE_NULL_CASE_LEASE_FOR_PARALLEL_PARITY',pid=os.getpid(),fds=released,remaining_seconds=stageleft(),worker_cap=2)
  available=max(0,2*(stageleft()-470));budget=min(allowance,available)
 else:available=max(0,stageleft()-1240);budget=min(allowance,available)
 if budget>=1:
  # The prefix-only root closure accepts the prior domain intersection first.
  if priordom is not None:
   t=tag+'_CONT_CLOSURE';ip=serialize(p,t,min(10,budget),bp);x=calls([dict(tag=t,input=ip,cap=min(10,budget),args=['--probe','-1',priordom])])[0];spent+=compact_native(x['op'])['elapsed_seconds'];budget=max(0,min(1198-spent,(2*(stageleft()-470)) if tag=='gate_null' else stageleft()-1240));bp=Path(str(x['op'])+'.bank')
  pb=probe_bank(tag+'_CONT_PROBE',source,bp,max(.1,budget));bp=ROOT/pb['bank']['path'];dom=ROOT/pb['domains']['path'];pb['prior_worker_seconds_charged']=spent;pb['combined_worker_seconds']=spent+pb['worker_seconds'];assert pb['combined_worker_seconds']<=1200
 else:
  t=tag+'_CONT_ROOT_ONLY';ip=serialize(p,t,10,bp);x=calls([dict(tag=t,input=ip,cap=10,args=['--probe','-1',priordom or '-'])])[0];o=compact_native(x['op']);bp=Path(str(x['op'])+'.bank');dom=Path(str(x['op'])+'.domains');pb=dict(status=o['status'],worker_seconds=o['elapsed_seconds'],prior_worker_seconds_charged=spent,time_cap_shortened=True,bank=pin(bp),domains=pin(dom))
 if stageleft()<(10 if pb['status']=='UNSAT' else 450 if tag=='gate_null' else 1220):checkpoint('CASE_'+tag,status='INCOMPLETE_TIME_LIMIT',blocker='Frozen1200-second decode no longer fits search reserve inside190-minute stage',repair=rr,probing=pb,final_bank=pin(bp));return
 t='DECODE_'+tag;ip=serialize(p,t,1200,bp);x=calls([dict(tag=t,input=ip,cap=1200,args=['--freq-order','--domains',dom])])[0]
 checkpoint('CASE_'+tag,status='SEALED',wall_seconds=clock('CONT_CASE_END_'+tag)-beg,repair=rr,probing=pb,decode=read(R/('SEAL_'+t+'.json')),final_bank=pin(bp),decoder_seconds=1200,all_outputs_sealed_before_answers=True,continuation=True)

def resume():
 assert (R/'CONTROLLER_MIGRATION_CLOSED.json').exists();assert not (R/'STAGE1.json').exists();request=G/'tmp/CONTROLLER_MIGRATION.request';request.unlink(missing_ok=True)
 cases=['EN_b','FI_c'];queue=[j for j in range(6) if not (R/f'POOL_gate_null_{j}.json').exists()];live=[];launched=[];burst_done=False;null_expanded=(R/'BANK_gate_null.json').exists()
 def start(args,label,role,cap):
  clock('resume_launch_'+label,True);fd=(G/'tmp'/(label+'.log')).open('w');p=tokenpopen(args,stdout=fd,stderr=subprocess.STDOUT,start_new_session=True,cwd=ROOT);event('CONTINUATION_CONTROLLERS',event='launch',tag=label,role=role,pid=p.pid,args=args);live.append(dict(p=p,fd=fd,label=label,role=role,cap=cap,start=awake()))
 try:
  while cases or queue or live or not null_expanded:
   if stageleft()<3:break
   case_live=any(z['role']=='case' for z in live);pool_live=any(z['role']=='pool' for z in live)
   # Finish one short tail restart on the first freed case slot, so the null
   # bank is ready before both plant decodes finish; all restart caps unchanged.
   burst=False
   if cases and cases[0]=='FI_c' and not case_live and pool_live and len(live)<2 and queue and not burst_done:
    j=min(queue,key=lambda j:([1200,1200,1200,600,600,600][j],j));cap=[1200,1200,1200,600,600,600][j]
    if stageleft()>cap+15:
     queue.remove(j);start([PY,'-B',str(ROOT/'scripts/rb1388_run.py'),'pool','gate_null',str(j)],f'CONT_POOL_gate_null_{j}','pool',cap+15);burst_done=True;burst=True
   permit_case=not case_live or (cases and cases[0]=='gate_null' and not queue and not pool_live)
   if cases and permit_case and len(live)<2 and not burst:
    tag=cases.pop(0);start([PY,'-B',__file__,'case',tag],'CONT_CASE_'+tag,'case',max(1,stageleft()-2));launched.append(tag)
   if queue and not pool_live and len(live)<2:
    j=queue.pop(0);cap=[1200,1200,1200,600,600,600][j]
    if stageleft()<cap+15:checkpoint('POOL_CAPPED_gate_null_'+str(j),status='NOT_LAUNCHED_STAGE1_TIME_LIMIT',requested_cap=cap,remaining_seconds=stageleft());queue=[]
    else:start([PY,'-B',str(ROOT/'scripts/rb1388_run.py'),'pool','gate_null',str(j)],f'CONT_POOL_gate_null_{j}','pool',cap+15)
   if not queue and not any(z['role']=='pool' for z in live) and not null_expanded:
    if all((R/f'POOL_gate_null_{j}.json').exists() for j in range(6)):
     checkpoint('POOLS_gate_null',status='SEALED',worker_seconds=sum(read(R/f'POOL_gate_null_{j}.json')['seconds'] for j in range(6)),components=[read(R/f'POOL_gate_null_{j}.json') for j in range(6)],controller_continuation=True)
     expand('gate_null');null_expanded=True;cases.append('gate_null')
    else:null_expanded=True
   for z in live[:]:
    p=z['p']
    if p.poll() is None and (awake()-z['start']>z['cap'] or stageleft()<3):os.killpg(p.pid,signal.SIGKILL)
    if p.poll() is None:continue
    p.wait();z['fd'].close();live.remove(z);event('CONTINUATION_CONTROLLERS',event='reap',tag=z['label'],role=z['role'],pid=p.pid,returncode=p.returncode,seconds=awake()-z['start']);
    if p.returncode!=0 and stageleft()>5:raise RuntimeError((z['label'],(G/'tmp'/(z['label']+'.log')).read_text()[-2500:]))
   monitor();time.sleep(1)
 finally:
  for z in live:
   if z['p'].poll() is None:os.killpg(z['p'].pid,signal.SIGKILL)
   z['p'].wait();z['fd'].close();event('CONTINUATION_CONTROLLERS',event='reap',tag=z['label'],pid=z['p'].pid,returncode=z['p'].returncode,stage_cap=True)
 for tag in ('EN_c','FI_b'):checkpoint('DROP_'+tag,status='NOT_LAUNCHED_TIME_LIMIT',reason='Remaining stage budget after required-case continuation cannot fit frozen builder plus pipeline')
 checkpoint('STAGE1',status='OUTPUTS_SEALED',continuation=True,launched=['EN_b','FI_c']+(['gate_null'] if (R/'BANK_gate_null.json').exists() else []),cases=[read(R/('CASE_'+t+'.json')) if (R/('CASE_'+t+'.json')).exists() else dict(tag=t,status='NOT_RUN_TIME_LIMIT') for t in TAGS],remaining_stage_seconds=stageleft())

if __name__=='__main__':
 if sys.argv[1]=='resume':resume()
 elif sys.argv[1]=='case':contcase(sys.argv[2])
