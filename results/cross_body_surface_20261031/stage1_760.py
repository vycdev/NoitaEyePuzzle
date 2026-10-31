print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
SPECS=[('751prose',PROSE/'packets.jsonl'),('750main',ROOT/'results/eye_return_ties_20261030/generated/main/packets.jsonl'),('750screen',ROOT/'results/eye_return_ties_20261030/generated/screen/packets.jsonl'),('752main',MAP/'packets.jsonl'),('752placement',ROOT/'results/map_corner_confirm_20261031/generated/placement/packets.jsonl'),('756strict',ROOT/'results/marathon38_20261031/generated/menu/packets.jsonl'),('758fresh',ROOT/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl')]
def classify(p,stage):
 if p.get('control')or 'pt'not in p:return None
 m=p.get('machine',p['id'])
 if m not in('K0','R_6_3','IRREG_R6_3','FRAME_PRODUCT_c32'):return None
 if stage=='751prose':fam='PROSE';w='natural'
 elif p.get('w')=='R0':fam='STRICT_R0'if stage in('756strict','758fresh')else'R0';w='R0'
 else:fam=p.get('id','').split('__')[0]if stage=='758fresh'else p.get('placement','SITES').split('_')[0];w=str(p.get('w'))
 return m,fam,w

def main():
 t=time.monotonic();clock('stage1_before');rows=[];missing=[];npaths=[]
 assert not load(P/'CONTROL_CHECKLIST.json')['first_cohort_started'] or (len(load(P/'REPAIRS.json')['postblock_no_value'])>=1 and not(P/'STAGE1_CHECKPOINT.json').exists())
 ck=load(P/'CONTROL_CHECKLIST.json');ck['first_cohort_started']=True;save('CONTROL_CHECKLIST.json',ck)
 with(G/'stage1_rows.jsonl').open('w')as f:
  for name,path in SPECS:
   if not path.exists():missing.append(str(path));continue
   n=0
   for p in stream(path):
    c=classify(p,name)
    if c is None:continue
    m,fam,w=c;z=tie_split(p);cell=f'{name}/{m}/{fam}/w{w}';matched=name=='758fresh'and((55<=z['events']<=95)if m=='FRAME_PRODUCT_c32'else(40<=z['events']<=60))
    r=dict(z,trial=p['trial'],id=p['id'],language=p['language'],machine=m,cell=cell,matched=matched);f.write(json.dumps(r,separators=(',',':'))+'\n');rows.append(r);n+=1
   npaths.append(dict(stream=name,n=n,path=str(path),bytes=path.stat().st_size));print(json.dumps(npaths[-1]),flush=True);clock(name+'_checkpoint')
 partial=G/'stage1_partial_before_launcher_fix.jsonl'
 if partial.exists():
  old=list(stream(partial));assert all(all(r.get(k)==v for k,v in o.items())for r,o in zip(rows,old));save('NO_VALUE_REPLAY.json',dict(status='PASS',identical_prefix_rows=len(old),repair=1))
 tab=summarize_ties(rows);above=[]
 for m in sorted(set(r['machine']for r in rows)):
  if any(z['machine']==m and z['S2_raw_unequal']['central95'][1]>=45 for z in tab.values()):above.append(m)
 label='UNEQUAL_CAPPED'if not above else'ABOVE_CAP: '+', '.join(above)
 save('STAGE1_TABLES.json',dict(status='REPORT_ONLY',label=label,machines_above=above,cells=tab,inputs=npaths,missing=missing,comparison=dict(Eye_all_lags=73,S2_count=66,S2_opportunities=1152,threshold45=45,chance=1152/83),scope='Built machines and saved sources only; no gate or scoreboard weight. S2 is the raw first32 body-pair statistic, with1152 opportunities; the later event bin separately also has1152 opportunities.'))
 checkpoint('stage1',t,status='DONE',rows=len(rows),label=label,raw_eye_opens=0)
if __name__=='__main__':main()
