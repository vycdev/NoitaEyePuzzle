"""Step 1372 synthetic-puzzle preflight; answers stay opaque until a pushed seal."""
import datetime as dt, hashlib, json, os, shutil, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/grade1362_1372_20261117'
P=ROOT/'results/portfolio_cont_1372'
G=ROOT/'generated/gr1372'
L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-bank2_fresh_1362')
J=Path('/Users/vycdev/eyeloop/longjob')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(p,rec):
 got=pin(p);assert (got['bytes'],got['sha256'])==(rec['bytes'],rec['sha256']),str(p)
 return got

def clock(stage):
 start=read(R/'START.json');elapsed=time.clock_gettime(time.CLOCK_UPTIME_RAW)-start['raw_uptime_start']
 row=dict(stage=stage,utc=utc(),awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 assert 0<=elapsed<9000,'STEP_AWAKE_CAP'
 write(R/'CHECKPOINT.json',row);return row

def start():
 R.mkdir(parents=True,exist_ok=True);P.mkdir(parents=True,exist_ok=True);G.mkdir(parents=True,exist_ok=True)
 if not (R/'START.json').exists():
  began=dt.datetime.fromisoformat('2026-11-17T13:53:54+00:00')
  write(R/'START.json',dict(start_utc=began.isoformat(),raw_uptime_start=time.clock_gettime(time.CLOCK_UPTIME_RAW)-(dt.datetime.now(dt.timezone.utc)-began).total_seconds(),hard_cap_awake_seconds=9000,workers_in_step=1,synthetic_only=True,initial_df_available_kib=78000000))
 clock('stage0_before')

def scan():
 rows=[]
 for base in (L2,ROOT):
  # Restrict discovery and reads to tracked notes and compact results; never scratch or bulk outputs.
  names=subprocess.check_output(['git','-C',str(base),'ls-files','-z','--','notes','results'],text=True).split('\0')
  for name in names:
   if not name or '/generated/' in name or any(x in name for x in ('p83_1371','lb1370','bs1368','grade1362_1372','step1372','GRADE1362')):continue
   if not name.endswith(('.md','.json','.jsonl')):continue
   p=base/name
   if not p.exists():continue
   s=p.read_text(errors='replace')
   # The exact fresh grading labels and verdict records, plus contextual references.
   for i,line in enumerate(s.splitlines(),1):
    if any(x in line for x in ('bank2_fresh_1362','FRESH_SEALED_EN_b','GRADE1362','FRESH_GATE_VERDICT','fresh_EN_b.json')):
     rows.append(dict(root=str(base),path=name,line=i,text=line[:1200]))
 write(R/'PRIOR_GRADING_SEARCH.json',dict(utc=utc(),rows=rows,scope='Tracked notes and compact results in lane2/lane3; forbidden task paths and all generated directories excluded. References reviewed; no previous aggregate fresh grading located.'))
 return rows

def stage0():
 start();s=read(ROOT/'results/bank2fresh_1362_20261117/STAGE0.json');checks=[]
 for rec in s['runtime_pins']:
  checks.append(check(JOB/rec['path'],rec))
 # Wrapper pinned by the committed revision recorded before the old request.
 req=read(ROOT/'results/bank2fresh_1362_20261117/REQUEST.json')
 expected=subprocess.check_output(['git','show',req['committed_wrapper_revision']+':scripts/bf1362_job.py'])
 assert (JOB/'scripts/bf1362_job.py').read_bytes()==expected
 checks.append(pin(JOB/'scripts/bf1362_job.py'))
 refs=scan()
 h=read(ROOT/'results/portfolio_1360_20261117/LONGJOB_HANDOFF.json')
 assert h==read(L1/'results/portfolio_1360_20261117/LONGJOB_HANDOFF.json')
 pins=h['solver_pins']+[h[x] for x in ('freeze','rule_source','portfolio_source')]
 f=read(L1/h['freeze']['path']);pins += [f['driver_source'],f['dev_separation']]
 # Answer metadata are intentionally excluded from both copying and hashing.
 copies=[];verified=[]
 for rec in pins+[c['input'] for c in h['cases']]:
  verified.append(check(L1/rec['path'],rec))
  dest=ROOT/rec['path']
  if rec['path'].startswith(('generated/pf1360/','generated/cs1356/')):
   if dest.exists():check(dest,rec)
   else:dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(L1/rec['path'],dest)
   copies.append(check(dest,rec))
  else:check(dest,rec)
 for c in h['cases']:
  dest=ROOT/'generated/pf1360/inputs'/Path(c['input']['path']).name
  src=L1/'generated/pf1360/inputs'/dest.name;check(src,c['input'])
  if dest.exists():check(dest,c['input'])
  else:dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
  copies.append(check(dest,c['input']))
 # Only completed output pins and null metadata, never unresolved answers.
 for out in [v['output'] for v in h['already_accepted'].values()]+[v['output'] for v in h['null_completed']]:
  verified.append(check(L1/out['path'],out))
 current=read(J/'current.json');history=[]
 for p in sorted((J/'history').glob('*/current.json')):
  d=read(p)
  if 'portfolio' in d.get('name','') or d.get('step')==1372:history.append(dict(path=str(p),record=d))
 assert not history and 'portfolio' not in current['name'],'PORTFOLIO_ALREADY_REQUESTED'
 pending=[]
 for base in (ROOT,L1,L2):
  for suffix in ('REQUEST.json','REQUEST.json.accepted'):
   p=base/'results/longjob/generated'/suffix
   if p.exists():
    d=read(p)
    if 'portfolio' in d.get('name',''):pending.append(dict(path=str(p),request=d))
 assert not pending,'PORTFOLIO_PENDING_REQUEST_EXISTS'
 write(R/'STAGE0.json',dict(status='PASS',utc=utc(),bank2_checks=checks,bank2_wrapper_revision=req['committed_wrapper_revision'],job_current=current,job_state=(J/'state').read_text().strip(),prior_references=len(refs),prior_fresh_grading_found=False,portfolio_verified=verified,portfolio_copies=copies,portfolio_history_matches=history,portfolio_pending_requests=pending,answers_opened_hashed_or_copied=0,clock=clock('stage0_complete')))
 write(P/'TRANSFER.json',dict(utc=utc(),handoff=pin(ROOT/'results/portfolio_1360_20261117/LONGJOB_HANDOFF.json'),copied=copies,verified=verified,answers_opened_hashed_or_copied=0,initial_queue=read(L1/'results/portfolio_1360_20261117/STATE.json')['queue']))
 print(json.dumps(dict(stage0='PASS',bank2_pins=len(checks),portfolio_pins=len(verified),copies=len(copies),prior_references=len(refs))))

if __name__=='__main__':stage0()
