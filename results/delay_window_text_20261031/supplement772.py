print('772_SUPPLEMENT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
import validate772 as Q
def run():
 clock('late_descriptive_recount_before');native();folder=ROOT/'results/clean_class_corner_20261031/generated/main';rr=[V.augment(r)for r in rows(folder/'rows.jsonl')if not r['control']];by={(r['trial'],r['id']):r for r in rr};chosen=collections.defaultdict(list)
 for a in['R_6_3_W2','K0_W2','K0_W1']:
  for lab,condition in[('RUN5',True),('nonRUN5',False)]:chosen[a+'/'+lab]=[r['trial']for r in rr if r['id']==a and r['RUN5']==condition][:256]
 want=collections.defaultdict(list)
 for name,ts in chosen.items():
  for t in ts:want[t,name.split('/')[0]].append(name)
 vals=collections.defaultdict(list)
 for q in rows(folder/'packets.jsonl'):
  names=want.get((q['trial'],q['id']))
  if not names:continue
  _,hs,n=R.detect(q['S']);data=collections.defaultdict(list)
  for h in hs[:n]:data[h.i,h.j,h.d].append((h.s,h.t))
  m=len(merge_intervals(data));z=dict(passages=n,merged_windows=m,extra_windows=n-m)
  for name in names:vals[name].append(z)
 old=read(ROOT/'results/marathon40_20261031/PASSAGE_SHORTFALL.json')['cells'];out={}
 for name,items in vals.items():
  actual={k:describe([v[k]for v in items])for k in['passages','merged_windows','extra_windows']};checks={k:canon(actual[k])==canon(old[name]['metrics'][k])for k in actual};assert all(checks.values()),(name,checks);out[name]=dict(n=len(items),metrics=actual,identical_to769=checks)
 ts=sorted({t for t,a in by if a=='K0_W1'}&{t for t,a in by if a=='R_6_3_W2'});pp={k:paired([by[t,'K0_W1'][k]for t in ts],[by[t,'R_6_3_W2'][k]for t in ts])for k in['RUN5','FS5','NOBIN5F','CM5F']};expected={'RUN5':[763,227],'FS5':[30,18],'NOBIN5F':[28,10],'CM5F':[1,4]}
 for k,p in pp.items():assert[p['n10'],p['n01']]==expected[k]
 rs=[r for r in rr if r['id']=='R_6_3_W2'];save('LATE_SAVED_COUNTS.json',dict(status='LATE_DESCRIPTIVE',zero_weight=True,merged=out,paired=pp,R63_W2_R=describe([r['R']for r in rs]),every_provided_count_confirmed=True,raw_Eye_reads=0))
 # Runtime measurement of the required759 independent physical routine, no new draw.
 start=time.monotonic();cpu=time.process_time();chars=blocks=0
 for q in rows(G/'pilot/packets.jsonl'):
  if q['control']:continue
  for pt,ct in zip(q['pt'],q['S']):chars+=Q.physical(q['key'],pt,ct)
  blocks+=1
  if blocks==20:break
 save('PHYSICAL_RUNTIME_PREFLIGHT.json',dict(status='DESCRIPTIVE_RUNTIME',blocks=blocks,characters=chars,seconds=time.monotonic()-start,own_cpu_seconds=time.process_time()-cpu,per_character_seconds=(time.monotonic()-start)/chars,all_pass=True,not_new_cohort=True));checkpoint('late_descriptive_recount')
if __name__=='__main__':globals()[sys.argv[1]]()
