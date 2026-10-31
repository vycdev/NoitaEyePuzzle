"""Exact-path, read-only import of step749 synthetic implementation."""
import datetime,hashlib,json,shutil,time
from pathlib import Path
R=Path(__file__).resolve().parent;REPO=R.parents[1];B=REPO/'results/first_class_ladder_20261030'
def save(n,x):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime(2026,10,31,0,48,21,tzinfo=datetime.timezone.utc)
 if not (R/'START.json').exists():save('START.json',dict(utc=start.isoformat(),monotonic=time.monotonic()-(now-start).total_seconds(),cap_seconds=14400,delivery_reserve=1500))
 pins=[]
 def cp(src,dst):
  p=R/dst;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p);pins.append(dict(source=str(src.relative_to(REPO)),copy=dst,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
 for name in ['adapter749.py','direct749.py','runtime749.py','consumers749.py']:cp(B/name,name)
 for name in ['sat555.py','encoder517.py','encoder476.py','source_probability.py','source_bounds.py','common555.py','core738.py','model518.py']:cp(B/'generated/code'/name,'generated/code/'+name)
 for tag in [463000008,463000009,744400002,749200000,749200001,749200100,749200101]:cp(B/f'generated/solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json')
 for tag,stem in [(749200100,'D1_0'),(749200101,'D1_1')]:cp(B/f'generated/solver/{stem}.output.json',f'generated/references/{tag}.json')
 cp(B/'generated/references/744400002.json','generated/references/744400002.json')
 save('COPY_PINS.json',pins)
 for n in ['solver','evaluator','references','oracle','rehearsal','rebuild']: (R/'generated'/n).mkdir(exist_ok=True)
 save('REPAIR_LOG.json',[])
if __name__=='__main__':main()
