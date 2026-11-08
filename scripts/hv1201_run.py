"""Foreground bounded remaining stages; solver work stays in timed own children."""
from hv1201_common import *
def run(script,*args):subprocess.run([PY,'scripts/'+script,*args],check=True)
def main():
 clock('foreground_continuation')
 # Wait without CPU polling until the prior foreground stage is pushed.
 while True:
  assert remaining()>6000,'Stage1 continuation no longer fits the hard window'
  if(R/'INDEPENDENT_PLANTS1201.json').exists():
   subprocess.run(['git','fetch','origin','main'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   q=subprocess.run(['git','cat-file','-e','origin/main:results/hostvar_1201_20261108/INDEPENDENT_PLANTS1201.json'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   if q.returncode==0:break
  time.sleep(20)
 if not(R/'FREEZE1201A.json').exists():run('hv1201_stage1.py','freeze')
 if not(R/'INDEPENDENT_EYE1201.json').exists():run('hv1201_stage1.py','eye')
 for v in('RTL','CARRY','A30'):
  if remaining()<3000:break
  if not(R/f'ADMIT_{v}1201.json').exists():run('hv1201_variants.py','controls',v)
 write(R/'STAGE2_COMPLETE1201.json',dict(admitted=[v for v in('RTL','CARRY','A30')if(R/f'ADMIT_{v}1201.json').exists()],variant_menu=pin(R/'VARIANTS1201.json')));checkpoint('stage2 host controls complete')
 powered=[]
 for v in('RTL','CARRY','A30'):
  if not(R/f'ADMIT_{v}1201.json').exists()or remaining()<3100:continue
  # Later pilots belong to the absorbing tail once stage3's suggested window passes.
  tailmode=bool(powered)or (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>8400
  run('hv1201_variants.py','tailpilot'if tailmode else'pilot',v)
  if read(R/f'PILOT_{v}1201.json')['status']=='POWERED':
   powered.append(v)
   if remaining()>3100:
    run('hv1201_variants.py','gate',v)
    if read(R/f'OWNER_GATE_{v}1201.json')['status']=='PASS':
     if remaining()>3630:run('hv1201_variants.py','eye',v)
     else:write(R/f'EYE_{v}1201.json',dict(status='UNRUN_TIME_LIMIT',blocker='Gate passed but1800second minimum plus30minute reserve cannot fit.'))
  if remaining()<3100:break
 clock('stage5_absorbing_tail')
 if remaining()>1600:run('hv1201_tail.py')
 write(R/'STAGES1201.json',dict(powered=powered,remaining_seconds=remaining(),stop_utc=dt.datetime.now(dt.timezone.utc).isoformat(),unpiloted=[v for v in('RTL','CARRY','A30')if not(R/f'PILOT_{v}1201.json').exists()],no_long_job_submitted=True))
 from hv1201_harness import child
 m=child(['scripts/hv1201_replay.py','--worker'],300,'final_physical_replay');assert m['reason']=='EXIT'
 checkpoint('stage5 bounded pilots gates and first-death tail complete')
if __name__=='__main__':main()
