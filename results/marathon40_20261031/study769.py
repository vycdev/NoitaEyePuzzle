print('769_STUDY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
def stage0():
 clock('stage0_start');B.native();pins=read(P766/'PINS.json');checked={}
 for n,h in pins['files'].items():assert sha(ROOT/n)==h;checked[n]=h
 for p in [P766/'base766.py',P766/'reduce766.py',P766/'cohort766.py']:checked[str(p.relative_to(ROOT))]=sha(p)
 save('PINS.json',dict(files=checked,inherited_native=pins['native'],watch_source=sha(ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp'),raw_eye_reads=0))
 qs=[]
 for q in rows(P766/'generated/main/packets.jsonl'):
  if not q['control'] and not q['id'].startswith('K0_LOW'):qs.append(q)
  if sum(q['id']=='K0_W1'for q in qs)==8:break
 rep=[q for q in qs if q['id']=='K0_W1'][:8];kk=keys([dict(trial=q['trial'],index=q['index'],A=len(q['key']['read']))for q in rep],G/'stage0keys2');replays=[]
 for q in rep:
  dial=q['id'].split('_')[-1];s=B.make_source(q['trial'],q['index'],dial);k=ODD.make_key('TWIN41_R6C3',kk[q['trial']]['keys']['R_6_3'],q['trial'])if q['id'].startswith('TWIN41')else kk[q['trial']]['keys'][q['machine']]
  new=B.packet(s,k,q['id'],q['stage']);assert canon(new)==canon(q),(q['id'],q['trial']);replays.append(dict(trial=q['trial'],id=q['id'],object_hash=digest(q)))
 save('STAGE0_REPLAY.json',dict(n=8,all_identical=True,objects=replays))
 old={(r['trial'],r['id']):r for r in itertools.islice(rows(P766/'generated/main/rows.jsonl'),256)};checks=[]
 for q in qs[:32]:
  r=R.score(q['S']);o=old[q['trial'],q['id']]
  for f in list(r):assert canon(r[f])==canon(o[f]),(q['trial'],q['id'],f)
  z=augment(o);checks.append(dict(trial=q['trial'],id=q['id'],gates=z['gates'],CM5=z['CM5'],RUN5=z['RUN5'],CM5F=z['CM5F'],n5=z['n5']))
 save('STAGE0_RECOUNT.json',dict(n=32,all_fields_equal=True,checks=checks));save('REPAIRS.json',dict(events=[],logic_repairs=0,no_value_repairs=0,formatting_repairs=0));seal(dict(controls_done=False,failed_control=False,complete=False,instrument=False,powered=False,eligible=False,killed=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0))
 save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserve_seconds=1500,namespace=769000000));clock('stage0_complete')
def stage1():
 import saved769
 saved769.run()
if __name__=='__main__':globals()[sys.argv[1]]()
