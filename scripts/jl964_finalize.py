"""Compact independent recount, draft/request and reproducible bulk manifests."""
import os,sys,json,hashlib,datetime,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_long_964_20261103';B=ROOT/'results/b2_eye_964_20261103';G=D/'generated'
def rd(p):return json.loads(Path(p).read_text())
def wr(p,z):p.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(rd(D/'START.json')['utc'])).total_seconds()
def used():return sum(rdline['seconds']for rdline in [json.loads(s)for s in(D/'MACHINE.jsonl').read_text().splitlines()])
def recount():
 from jl964_collect import collect
 reports={}
 for name in ['pilot_rungs','pilot_null','pilot_resume','pilot_strong_L']:
  reports[name]=collect(G/name)
 a=rd(D/'PARTITION_PILOT.json');b=rd(D/'RUNG_PILOT.json');c=rd(D/'NULL_PILOT.json');d=rd(D/'RESUME_TEST.json');assert all(x['passed']for x in [a,b,c,d])
 assert reports['pilot_rungs']['keys']==3 and reports['pilot_strong_L']['keys']==1 and reports['pilot_null']['keys']==0
 z=dict(passed=True,pilot_checks=dict(partition=a['passed'],rungs=b['passed'],nulls=c['passed'],resume=d['passed']),reports=reports,secret_recovery_keys=0,planted_rung_keys=4,no_Eye_in_joint=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());wr(D/'RECOUNT.json',z);return z

def draft():
 assert rd(D/'PILOT.json')['label']=='PILOT_PASSES';assert rd(D/'RECOUNT.json')['passed']
 request=dict(name='joint_long_964_20261103',step=964,command=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/jl964_longjob.py','--resume'],max_hours=44,workers=2,purpose='Owner step964: exact origin/label/action cube search on two secret-key synthetic passage plants, arms K/KL then L and two negative arms; independent948 re-encryption; no network or Eye input.')
 wr(D/'REQUEST_DRAFT_JL964.json',dict(**request,draft_only=True,prerequisites=['PILOT_PASSES','code/protocol pushed','B2 slot collected','slot idle']))
 return request

def freeze():
 files={}
 for name in ['common','geometry','smt','cube','worker','longjob','collect','witness']:
  p=ROOT/'scripts'/('jl964_'+name+'.py');files[str(p.relative_to(ROOT))]=sha(p)
 for name in ['scripts/jlp948_independent.py','scripts/arc_tied_935_check.py','results/crib_rung_20261102/independent916.py','results/crib_rung_20261102/pins/sampler867.py','results/crib_rung_20261102/FORM.json']:
  files[name]=sha(ROOT/name)
 answers={str((G/'answers'/f'{name}.json').relative_to(ROOT)):sha(G/'answers'/f'{name}.json')for name in ['plant0','plant1','null']}
 wr(D/'CODE_FREEZE.json',dict(files=files,answers=answers,protocol_sha256=sha(D/'JOINT_LONG_PROTOCOL.json'),inputs_sha256=sha(D/'INPUTS.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def preseed():
 import shutil
 assert not(G/'STATE.json').exists(),'formal job already started'
 from jl964_collect import collect
 rows=[];collections=[]
 for name in ['pilot_twenty','pilot_twenty_KL']:
  source=G/name;z=collect(source);assert z['cubes']==1;collections.append(z)
  for p in (source/'completed').glob('*.json'):
   dst=G/'completed'/p.name;dst.parent.mkdir(exist_ok=True)
   if not dst.exists():shutil.copyfile(p,dst)
   assert sha(p)==sha(dst);rows.append(dict(path=str(dst.relative_to(ROOT)),sha256=sha(dst)))
 wr(D/'PRESEEDED_CUBE.json',dict(passed=True,rows=rows,source='two frozen1200s K/KL_plant0 origin0 pilot cubes; same inputs and exact partition; reuse both completions, never rerun them',job_clock='44h starts in actual job; local pilot time separately charged',collections=collections))

def request():
 req=draft();status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip();assert any(x in status for x in ['finished','failed','expired','stopped','idle','no current']),status
 gate=rd(B/'GATE_VERDICT_B2.json');assert gate['slot_label']=='SLOT_COLLECTED'
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for p in [ROOT/'scripts/jl964_longjob.py',D/'JOINT_LONG_PROTOCOL.json',D/'PILOT.json',D/'CODE_FREEZE.json']:
  assert subprocess.check_output(['git','show',commit+':'+str(p.relative_to(ROOT))])==p.read_bytes()
 # All requested solver bytes and offline packets must already be published
 # or present in the runner's source clone. Never overwrite another request.
 dest=ROOT/'results/longjob/generated/REQUEST.json'
 if dest.exists():
  old=rd(dest);assert old['name']=='joint_longrun_962_20261103',old
 wr(dest,req);wr(D/'REQUEST_RECORD.json',dict(label='JOB_REQUESTED',request=req,code_commit=commit,slot_status=status,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),request_sha256=sha(dest)))

def manifest():
 groups=[]
 for parent in [G,B/'generated']:
  if not parent.exists():continue
  out=parent/'BULK_MANIFEST.jsonl';rows=0;total=0
  with out.open('w')as f:
   for p in sorted(parent.rglob('*')):
    if not p.is_file()or p==out:continue
    n=p.stat().st_size;row=dict(path=str(p.relative_to(ROOT)),bytes=n,sha256=sha(p));f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');rows+=1;total+=n
  groups.append(dict(root=str(parent.relative_to(ROOT)),files=rows,bytes=total,manifest=str(out.relative_to(ROOT)),manifest_bytes=out.stat().st_size,manifest_sha256=sha(out)))
 commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/jl964_sources.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/jl964_prepare.py (fresh generated root, existing frozen protocol)','LONGJOB_WORKERS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/jl964_pilot.py all','LONGJOB_WORKERS=2 /Users/vycdev/eyeloop/venv/bin/python -B scripts/jl964_longjob.py --resume','/Users/vycdev/eyeloop/venv/bin/python -B scripts/jl964_collect.py results/joint_long_964_20261103/generated','/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2e964_stage.py collect (read-only B2 job copy)']
 wr(D/'GENERATED_MANIFEST.json',dict(groups=groups,total_bytes=sum(r['bytes']for r in groups),reproduction=commands,dependencies='Python3.12 venv,numpy,z3,clang++; no runtime network or Eye input in joint job; frozen pinned public texts provisioned offline'))

if __name__=='__main__':globals()[sys.argv[1]]()
