"""Bounded two-worker real-recovery executor. All outputs sealed before grading."""
from jlr962_common import *
import subprocess,copy,random,concurrent.futures
PY='/Users/vycdev/eyeloop/venv/bin/python'

def supplied(name,arm,forecast=False):
 p=read(G/'inputs'/f'{name}.json');t=read(G/'answers'/f'{name}.json');k=t['key'];p=copy.deepcopy(p);p['fixed']={}
 if arm in ('K','KL'):p['crib']=t['source']['pt']
 if arm=='L':p['fixed']['D']=k['D']
 if arm=='A':p['fixed']['actions_partial']={str(a):maps(k)[a*83:(a+1)*83]for a in range(27)}
 if arm=='KL':p['affine_prior']=True
 if forecast:p['forecast']=dict(seed=962300000+['K','L','A','KL'].index(arm)*10+int(name[-1]) if name!='null' else 962300099,cube_cap=1)
 return p

def call(tag,p,cap):
 ip=G/'inputs'/f'{tag}.json';op=G/'outputs'/f'{tag}.json';p=copy.deepcopy(p);p['build_progress']=str(G/'outputs'/f'{tag}.BUILD.json');write(ip,p);start=time.monotonic()
 proc=subprocess.Popen([PY,'-B','scripts/jlr962_smt.py',str(ip),str(op),'--cap',str(cap-.5)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 write(G/'outputs'/f'{tag}.PID.json',dict(pid=proc.pid,tag=tag,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 try:
  _,err=proc.communicate(timeout=cap)
  if proc.returncode:raise RuntimeError((tag,proc.returncode,err[-5000:]))
  z=read(op)
 except subprocess.TimeoutExpired:
  proc.terminate()
  try:_,err=proc.communicate(timeout=5)
  except subprocess.TimeoutExpired:proc.kill();_,err=proc.communicate()
  z=dict(status='UNKNOWN',external_cap=True,seconds=time.monotonic()-start,key=None,plaintext=[])
 elapsed=time.monotonic()-start;z.update(tag=tag,input=pin(ip),charged_seconds=elapsed);write(op,z)
 return dict(tag=tag,status=z['status'],seconds=elapsed,output=pin(op),input=pin(ip))

def calibration():
 clock('calibration_before');rows=[]
 for i,name in enumerate(['plant0','plant1','null']):
  p=supplied(name,'A');t=read(G/'answers'/f'{name}.json');k=t['key'];order=random.Random(962400000+i).sample(range(83),83);count=62 if i==0 else 83
  p['fixed']['D_partial']={str(q):k['D'][q]for q in order[:count]};p['fixed']['relative_read']=[(x-k['read'][0])%83 for x in k['read']]
  p['forecast']=dict(seed=962410000+i,cube_cap=1,calibration=True)
  row=call('calibration'+str(i),p,600);rows.append(row);charge(row['tag'],row['seconds']);write(D/'CALIBRATION_PROGRESS.json',dict(rows=rows));print(canon(row),flush=True)
 full=[read(x['output']['path'])for x in rows];label='CALIBRATED' if all(x.get('calibrated')for x in full) else 'FORECAST_UNRELIABLE'
 write(D/'CALIBRATION.json',dict(label=label,rows=rows,detail=[{k:v for k,v in z.items()if k not in ('full','sample','statistics')}for z in full]));clock('stage1_complete',label=label);write(D/'STAGE1_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),label=label,machine_seconds=used()))

def mainarms():
 clock('stage2_before');jobs=[]
 caps=read(D/'JOINT_PROTOCOL.json')['direct_caps_seconds']
 # Paired plants share the same arm cap and neither is graded during execution.
 for arm in ['K','L','A','KL']:
  for name in ['plant0','plant1']:jobs.append((arm+'_'+name,supplied(name,arm),caps[arm]))
 rows=[];pending=[]
 for job in jobs:
  op=G/'outputs'/f'{job[0]}.json'
  if op.exists():
   z=read(op);rows.append(dict(tag=z['tag'],status=z['status'],seconds=z['charged_seconds'],output=pin(op),input=z['input']))
  else:pending.append(job)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  fut={pool.submit(call,*job):job[0]for job in pending}
  for f in concurrent.futures.as_completed(fut):
   r=f.result();rows.append(r);charge(r['tag'],r['seconds']);write(D/'ARMS_PROGRESS.json',dict(rows=rows));clock('arm_complete',tag=r['tag'],status=r['status'],seconds=r['seconds'])
 write(D/'ARMS_SEAL.json',dict(outputs=[r['output']for r in rows],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True));write(D/'ARMS.json',dict(rows=sorted(rows,key=lambda x:x['tag']),sealed=True))
 clock('stage2_direct_complete');write(D/'STAGE2_DIRECT_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),machine_seconds=used()))

def forecasts():
 clock('forecast_before');rows=[]
 for arm in ['K','L','A','KL']:
  for name in ['plant0','plant1']:
   z=read(G/'outputs'/f'{arm}_{name}.json')
   if z['status']=='SAT':continue
   r=call('forecast_'+arm+'_'+name,supplied(name,arm,True),25);rows.append(r);charge(r['tag'],r['seconds']);print(canon(r),flush=True);write(D/'FORECAST_PROGRESS.json',dict(rows=rows))
 write(D/'FORECAST.json',dict(calibration=read(D/'CALIBRATION.json')['label'],rows=rows));clock('forecast_complete')

def wrong():
 clock('wrong_before');jobs=[]
 for i,name in enumerate(['plant0','plant1']):
  t=read(G/'answers'/f'{name}.json');true=tuple(t['affine']);values=[(a,b)for a in range(1,83)for b in range(83)if (a,b)!=true];pick=random.Random(962200000+i).sample(values,20)
  for j,(a,b)in enumerate(pick):
   p=supplied(name,'L');p['fixed']['D']=[(a*q+b)%83 for q in range(83)];p['wrong_affine']=[a,b];jobs.append((f'wrong_{name}_{j:02d}',p,60))
 rows=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  futures={pool.submit(call,*j):j[0]for j in jobs}
  for f in concurrent.futures.as_completed(futures):
   r=f.result();rows.append(r);charge(r['tag'],r['seconds']);write(D/'WRONG_PROGRESS.json',dict(rows=rows));clock('wrong_complete',tag=r['tag'],status=r['status'],seconds=r['seconds'])
 write(D/'WRONG_SEAL.json',dict(outputs=[r['output']for r in rows],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));write(D/'WRONG_NAMINGS.json',dict(rows=sorted(rows,key=lambda x:x['tag']),sampled_per_plant=20))
 # Every censored wrong naming gets its own uniform origin-cube sample.
 forecasts=[]
 for r in rows:
  if r['status']!='UNKNOWN':continue
  p=read(r['input']['path']);p['forecast']=dict(seed=962500000+len(forecasts),cube_cap=1)
  rr=call('fc_'+r['tag'],p,20);forecasts.append(rr);charge(rr['tag'],rr['seconds']);write(D/'WRONG_FORECAST_PROGRESS.json',dict(rows=forecasts));print(canon(rr),flush=True)
 write(D/'WRONG_FORECAST.json',dict(rows=forecasts));clock('stage2_complete');write(D/'STAGE2_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),machine_seconds=used()))
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['calibration','arms','forecast','wrong']);args=ap.parse_args();{'calibration':calibration,'arms':mainarms,'forecast':forecasts,'wrong':wrong}[args.stage]()
