"""Explicit read-only dependency copy; no target loaders."""
import datetime,hashlib,json,shutil,time
from pathlib import Path
R=Path(__file__).resolve().parent; REPO=R.parents[1]; B=REPO/'results/discovery_runtime_cost_20261030'
def save(n,v):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 assert not (R/'START.json').exists()
 # Conservative start is the first tool's UTC reading, not script creation.
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime(2026,10,30,21,55,58,tzinfo=datetime.timezone.utc)).total_seconds()
 save('START.json',dict(utc='2026-10-30T21:55:58Z',monotonic=time.monotonic()-elapsed,cap_seconds=14400,delivery_reserve=1500))
 pins=[]
 def cp(src,dst):
  p=R/dst;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p);pins.append(dict(source=str(src.relative_to(REPO)),copy=dst,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
 for n in ['sat555.py','encoder517.py','encoder476.py','source_probability.py','source_bounds.py','common555.py','core738.py','model518.py']:
  cp(B/'generated/code738'/n,'generated/code/'+n)
 cp(B/'direct744.py','direct749.py');cp(B/'runtime744.py','runtime749.py')
 for tag in [463000008,463000009,744400002,744400005]:
  cp(B/f'generated/solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json')
  if tag<744000000:cp(B/f'generated/references/{tag}.json',f'generated/references/{tag}.json')
  else:cp(B/f'generated/solver/main_N11_{tag}.output.json',f'generated/references/{tag}.json')
 save('COPY_PINS.json',pins)
 save('EXPECTED_CONTROLS.json',dict(first_class_catalogue_membership=[744400002,744400005],complete_empty=[463000008,463000009],cap='UNKNOWN',root_saved='all nine clock0 only; G=116/125; G_r=1',mode='no plant access in solver; first physically valid positive-source class',labels=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','EYE_USEFUL','EYE_AMBIGUOUS','EYE_CAPPED','MIXED','NOT_RUN','N13_USEFUL','N13_CAPPED']))
if __name__=='__main__':main()
