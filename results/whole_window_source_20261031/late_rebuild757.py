import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import late_descriptive757 as Late

def main():
 clock('late_descriptive_before',delivery=True);files=[];original_save=Late.save
 def first(n,x,base=None):
  files.append(n);original_save(n,x,base or P)
 Late.save=first
 for fn in (Late.map_recount,Late.reliability,Late.extras,Late.cohort_extras):fn()
 slow=G/'slow_late_outputs'
 for old in slow.glob('*.json'):assert canon(load(P/old.name))==canon(load(old)),old.name
 empty=G/'late_empty_rebuild';empty.mkdir(exist_ok=False)
 def second(n,x,base=None):original_save(n,x,base or empty)
 Late.save=second
 for fn in (Late.map_recount,Late.reliability,Late.extras,Late.cohort_extras):fn()
 for n in files:assert canon(load(P/n))==canon(load(empty/n)),n
 save('LATE_DESCRIPTIVE_REBUILD.json',dict(status='PASS',tables=files,empty_directory=str(empty.relative_to(ROOT)),all_canonical_JSON_identical=True,not_used_by_any_gate=True));clock('late_descriptive_checkpoint',delivery=True)
if __name__=='__main__':main()
