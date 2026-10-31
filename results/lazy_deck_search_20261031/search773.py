print('773_SEARCH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from guard773 import install
install()
from native773 import *
from source773 import probability,tree
from independent773 import replay

def run(tag,seed,schedule,cap,phase='instrument',initial=None,maxeval=None,source_check=True):
 pk=packet(tag);p=pk['params'];e=Eval(pk);w=time.monotonic();c=time.process_time();search=Search(pk,seed,schedule,initial);last={};badfull=0;tested=set();candidates=0;result=None
 while time.monotonic()-w<cap and time.process_time()-c<cap:
  last,hit=search.step(count=100 if schedule==3 else 500,cap=20000)
  if hit:
   candidates+=1;k=complete_key(hit['key'],hit['binding']);text=split(hit['text'],p['lengths']);assert legal(k,p)
   if replay(k,text)!=pk['ciphertext']:
    result=dict(status='FAILED_CONTROL',reason='physical replay mismatch');break
   keytext=tuple(canon(flatten(text)))
   if keytext not in tested:
    tested.add(keytext)
    if tree(text)==p['prefix'] and (not source_check or probability(p,text)>0):
     result=dict(status=('FOUND' if source_check else 'FULL_TREE') if time.monotonic()-w<=cap and time.process_time()-c<=cap else 'CAP_LATE_FINISH',key=k,text=text,canonical=list(keytext),physical=True,tree=True,source_positive=True if source_check else None,source=str(probability(p,text)) if source_check else None,first_cpu=time.process_time()-c,first_wall=time.monotonic()-w);break
   badfull+=1
  if maxeval is not None and last.get('evaluations',0)>=maxeval:break
 search.close()
 if result is None:result=dict(status='CAP',first_cpu=None,first_wall=None,physical=None,tree=None,source_positive=None)
 return dict(tag=tag,n=p['n'],a=p['a'],phase=phase,seed=seed,schedule=schedule,cap=cap,cpu=time.process_time()-c,wall=time.monotonic()-w,full_candidates=candidates,failed_source_candidates=badfull,distinct_finished_texts=len(tested),**last,**result)
if __name__=='__main__':
 stage=sys.argv[1];clock(stage+'_before')
 if stage=='pilot':
  rows=[]
  for schedule in range(3):
   for j,tag in enumerate(range(753100000,753100004)):
    r=run(tag,773600000+schedule*100+j,schedule,5,'pilot');rows.append(r);save('generated/pilot_rows.json',rows);print('PILOT',schedule,tag,r['status'],r['first_cpu'],flush=True)
  def rank(s):
   rr=[r for r in rows if r['schedule']==s];hits=[r for r in rr if r['status']=='FOUND'];return (-len(hits),__import__('statistics').median([r['evaluations'] for r in hits]) if hits else float('inf'),s)
  selected=min(range(3),key=rank);save('SCHEDULE.json',dict(selected=selected,rule='Most first classes on four N7-only 5s pilots; tie lower median evaluation count; then lower schedule index.',pilot_excluded=True,rows=[{k:v for k,v in r.items() if k not in ['key','text','canonical']} for r in rows]));print('SCHEDULE_SELECTED',selected,flush=True)
 elif stage=='instrument':
  from consumers773 import instrument
  rows=[];randoms=[];selected=read('SCHEDULE.json')['selected']
  tags=list(range(753100000,753100004))+list(range(463000000,463000008))
  for j,tag in enumerate(tags):
   for sc,collection in [(selected,rows),(3,randoms)]:
    r=run(tag,773610000+j*10+(sc==3),sc,120,'instrument' if sc!=3 else 'random_instrument');collection.append(r);save('generated/instrument_rows.json',rows);save('generated/random_instrument_rows.json',randoms);print('INSTRUMENT',tag,sc,r['status'],r['first_cpu'],r.get('evaluations'),flush=True)
  save('INSTRUMENT_GATE.json',dict(pass_all=instrument(rows,randoms),anneal=[{k:v for k,v in r.items() if k not in ['key','text','canonical']} for r in rows],random=[{k:v for k,v in r.items() if k not in ['key','text','canonical']} for r in randoms]))
 elif stage=='ladder':
  assert read('INSTRUMENT_GATE.json')['pass_all'];selected=read('SCHEDULE.json')['selected'];rows=[]
  tags=list(range(753500000,753500006))+[749200100,749200101,749200000,749200001,749200200,749200201,744400002]+list(range(753100300,753100304))
  for j,tag in enumerate(tags):
   r=run(tag,773620000+j,selected,240,'ladder');rows.append(r);save('generated/ladder_rows.json',rows);print('LADDER',tag,r['status'],r['first_cpu'],r.get('evaluations'),r.get('best_DL'),flush=True)
  save('LADDER_ROWS.json',[{k:v for k,v in r.items() if k not in ['key','text','canonical']} for r in rows])
 clock(stage+'_checkpoint')
