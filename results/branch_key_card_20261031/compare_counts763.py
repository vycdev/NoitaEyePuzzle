print('COMPARE_COUNTS763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
def compute():
 vv=collections.defaultdict(list);eye=load(P/'EYE_RECOUNT.json')['rank_E8'];out={}
 for q in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if q['control']or q['id']not in ('K0','K0_LOW','R_6_3')or len(vv[q['id']])>=300:continue
  vv[q['id']].append(rank(q['S']))
  if all(len(vv[a])==300 for a in ('K0','K0_LOW','R_6_3')):break
 for a,v in vv.items():out[a]=dict(n=len(v),rank_bins=[statistics.median(r['rank_bins'][k]for r in v)for k in range(5)],rank_E8=statistics.median(r['rank_E8']for r in v),at_or_below_Eye=sum(r['rank_E8']<=eye for r in v)/len(v),exact95=D.interval(sum(r['rank_E8']<=eye for r in v),len(v)))
 rec=load(P/'SAVED_RECOUNT.json');return dict(status='REPORT_ONLY',first300=out,Xc={a:rec['cells']['761/'+a]['Xc_table']for a in ('K0','R_6_3','K0_LOW','IRREG_R6_3','K0_BRANCH')},X18=rec['cells']['761/K0']['X18'])
if __name__=='__main__':
 native();x=compute();assert canon(x)==canon(load(P/'OWNER_COUNT_COMPARISON.json'));out=G/'owner_counts_empty';out.mkdir(exist_ok=True);save('OWNER_COUNT_COMPARISON.json',x,out);save('OWNER_COUNTS_REBUILD.json',dict(status='PASS',hash=digest(x)))
