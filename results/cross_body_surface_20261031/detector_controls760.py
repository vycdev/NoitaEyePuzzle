print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from detector760 import detect
from slow760 import recount

def main():
 t=time.monotonic();clock('null_detector_controls_before');keys=('i','j','start','other_start','length');checked=[];counts=collections.Counter()
 for p in stream(PROSE/'packets.jsonl'):
  if counts[p['language']]>=4:continue
  new=detect(p['S']);old=p['H'];assert sorted(tuple(h[k]for k in keys)for h in new)==sorted(tuple(h[k]for k in keys)for h in old)
  checked.append(dict(id=p['id'],trial=p['trial'],language=p['language'],passages=len(new)));counts[p['language']]+=1
  if sum(counts.values())==8:break
 nulls=[];counts=collections.Counter()
 for p in stream(PROSE/'nulls.jsonl'):
  if counts[p['language']]>=2:continue
  H=detect(p['S']);a=surface(p['S'],H);b=recount(p['S'],H);assert all(a[tag][f]==b[tag][f]for tag in b for f in ('C','Op'))
  nulls.append(dict(id=p['id'],trial=p['trial'],language=p['language'],passages=len(H),counts_sha256=objsha(b)));counts[p['language']]+=1
  if sum(counts.values())==4:break
 save('NULL_DETECTOR_CONTROLS.json',dict(status='PASS',originals=checked,nulls=nulls,detector_source=dict(path='results/flat_arm_redteam_20261030/core751.cpp',sha256=sha(ROOT/'results/flat_arm_redteam_20261030/core751.cpp')),binding_sha256=sha(P/'detector760.py'),meaning='Missing H on saved null packets reconstructed with the unchanged own detector, never with parent H. Existing original values unchanged; checked before first null surface cohort.'))
 x=load(P/'CONTROL_LEDGER.json');x['items']['null_own_detector']=dict(role='DESCRIPTIVE',status='DONE',receipt='NULL_DETECTOR_CONTROLS.json');x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);seal_state();ck=load(P/'CONTROL_CHECKLIST.json');ck['items']=x['items'];save('CONTROL_CHECKLIST.json',ck)
 checkpoint('null_detector_controls',t,status='PASS')
if __name__=='__main__':main()
