print('STEP873 CLOSURE RESOLUTION',flush=True)
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from study873 import jsonlines,ownrows
from scipy import stats
clock('866_uncapped_before');old={};new=[];pins=[];examples=[]
for part in range(2):
 folder=Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_lawful_support_parity_20261102/generated/main')/f'part{part}'
 rr={r['trial']:r for r in jsonlines(folder/'rows.jsonl') if r['id']=='I_ARC'}
 p=folder/'packets.jsonl';pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for z in jsonlines(p):
  if z['id']!='I_ARC':continue
  # Redetect from the stored synthetic output; no reliance on historical H.
  w=detect(z['S']);count=closures(w);r=rr[z['trial']]
  assert r['closures']==min(count,69),(r['trial'],r['closures'],count)
  new.append(dict(trial=r['trial'],closures=count,old=r['closures'],language=r['language']))
  if count>69 and len(examples)<4:examples.append(dict(trial=r['trial'],windows=w,exact=count,saved=r['closures']))
 x=[r['closures'] for r in ownrows('rebuild')];y=[r['closures'] for r in new]
write(G/'866_uncapped.json',new)
tests=read(D/'REBUILD_COMPARISON.json');write(D/'REBUILD_COMPARISON_BEFORE_CAP_RESOLUTION.json',tests)
for r in tests['tests']:
 if r['reference']=='866/I_ARC' and r['metric']=='closures':r.update(old_mean=sum(y)/len(y),p=float(stats.ks_2samp(x,y).pvalue),definition='Both exact uncapped, historical synthetic packets recounted')
order=sorted(range(len(tests['tests'])),key=lambda i:tests['tests'][i]['p']);v=0
for rank,i in enumerate(order):
 r=tests['tests'][i];v=max(v,min(1,r['p']*(len(order)-rank)));r['holm_p']=v
tests['disagreements']=[r for r in tests['tests'] if r['holm_p']<.002];tests['minimum_adjusted_p']=min(r['holm_p'] for r in tests['tests']);write(D/'REBUILD_COMPARISON.json',tests)
write(D/'CLOSURE_RESOLUTION.json',dict(n=len(new),historical_cap=69,above_cap=sum(r['closures']>69 for r in new),all_saved_equal_min_exact69=True,source='independent_floors784.py floors returns cycles(raw_windows,69); merged counter uncapped. 866 reused this observer.',correct_side='873 and872 exact uncapped are right for this task;866 stored raw closures are capped. No historical files modified.',examples=examples,pins=pins,uncapped_mean=sum(y)/len(y),resolved_tests=tests['disagreements']))
clock('866_uncapped_complete',n=len(new),above_cap=sum(r['closures']>69 for r in new),remaining_disagreements=len(tests['disagreements']))
