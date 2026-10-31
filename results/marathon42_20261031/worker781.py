print('781_WORKER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
def stage0(slot):
 clock('stage0_before',slot=slot)
 if slot==0:
  files=['results/map_corner_redteam_20261031/run759.py','results/map_corner_redteam_20261031/keys759.cjs','results/map_corner_redteam_20261031/source759.py','results/floor_multiplicity_20261031/common770.py','results/floor_multiplicity_20261031/reduce770.py','results/restart_anatomy_20261031/kernel768.py','results/flat_arm_redteam_20261030/factory751.cjs','results/sticky_class_dose_20261030/source748.cjs','results/flat_arm_redteam_20261030/core751.cpp','results/dial_fair_bx_20261031/reduce778.py','results/dial_fair_bx_20261031/base778.py','results/key_selected_return_20261031/boot754.py','results/solver_portfolio_eye_20261031/watch765.cpp']
  save('PINS.json',dict(files=[dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in files],unedited=True))
  m=module751();checked=[];counts=collections.Counter()
  for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
   if q['id'] not in ('K0','R_6_3') or counts[q['id']]>=8:continue
   assert [m.codec(q['key'],p) for p in q['pt']]==q['S'];assert [m.codec(q['key'],p,physical=True) for p in q['S']]==q['pt']
   checked.append(dict(trial=q['trial'],id=q['id'],object_hash=digest(q),cipher_hash=digest(q['S']),physical_roundtrip=True));counts[q['id']]+=1
   if sum(counts.values())==16:break
  assert dict(counts)=={'K0':8,'R_6_3':8};save('SAVED_PHYSICAL_REPLAY.json',dict(status='DONE',blocks=checked,counts=dict(counts),qualification='Object seed regeneration additionally runs in Stage 1; this independently re-encodes and physically decodes saved objects.'))
 else:
  counts=collections.defaultdict(list)
  for r in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/rows.jsonl'):
   if not r['control']:counts[r['id']].append(r)
  save('SAVED_PROSE_COUNTS.json',{a:dict(n=len(v),J_median=statistics.median(r['J'] for r in v),legacy_graph_M_median=statistics.median(r['M'] for r in v)) for a,v in counts.items()})
  # Native versus separate Python diagonal implementation on full-size saved sources.
  nn=0
  for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
   if q['id']!='K0':continue
   for s in [0,3]:assert canon(census(q['pt'],s))==canon(slow_census(q['pt'],s))
   nn+=1
   if nn==8:break
  save('CENSUS_CONTROLS.json',dict(status='DONE',full_size_sources=nn,settles=[0,3],implementations='C++ diagonal maximal runs versus separate Python implementation; independent graph closure is added in validation.'))
 checkpoint('stage0',slot,status='DONE')
def dispatch(stage,slot):
 if stage=='stage0':return stage0(slot)
 if stage=='stage1':
  import saved781;return saved781.run(slot)
 if stage=='savedfinish':
  import saved781;return saved781.finish_saved(slot)
 if stage=='complete1':
  if slot==1:
   import saved781;return saved781.run(1)
  stage0(1)
  import saved781,decision781
  saved781.finish_saved(0);decision781.controls()
  import extra781;return extra781.run()
 if stage=='census':
  import sources781;return sources781.run(slot)
 if stage=='validate':
  import validate781;return validate781.run(slot)
 if stage=='controls':
  import cohort781;return cohort781.prepare_pilot(slot)
 if stage=='pilot':
  import cohort781;return cohort781.pilot_arms(slot)
 if stage=='finishcontrols':
  import reduce781;return reduce781.finish_controls()
 if stage=='finishpilot':
  import reduce781;return reduce781.finish_pilot()
 if stage=='main':
  import cohort781;return cohort781.main_cohort(slot)
 if stage=='validatemain':
  import validate_main781;return validate_main781.run(slot)
 if stage=='fullcontrols':
  import adapter781;return adapter781.consumer_rehearsal()
 if stage=='finalmain':
  import final781;return final781.reduce_main()
 if stage=='supplement':
  import supplement781;return supplement781.run()
 if stage=='validation_bundle':
  if slot==0:
   import adapter781;adapter781.consumer_rehearsal()
  import validate_main781;return validate_main781.run(slot)
 if stage=='validation_afterrepair':
  if slot==0:
   import adapter781;adapter781.consumer_rehearsal()
   import validate_main781;return validate_main781.run(0)
  import late_extra781;return late_extra781.run()
 if stage=='rebuild_bundle':
  if slot==0:
   import rebuild781;return rebuild781.run()
  import supplement781;return supplement781.run()
 raise ValueError(stage)
if __name__=='__main__':dispatch(sys.argv[1],int(sys.argv[2]))
