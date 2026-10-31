print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from stage2_760 import SPECS

def summarize_shape(saved,rows):
 out={}
 for s,arm in sorted({(r['stream'],r['arm'])for r in saved}):
  v=[r for r in saved if r['stream']==s and r['arm']==arm];allv=[r for r in rows if r['stream']==s and r['arm']==arm]
  out[s+'/'+arm]=dict(selected_n=len(v),within_raw_rate83=[desc([r['within83'][k]for r in v])for k in range(12)],selected_cross_M_rate83=[[desc([r['cross83'][d][l]for r in v])for l in range(5)]for d in range(7)],full_cross_M_near_rate83_by_lag=[desc([83*sum(r['M']['C'][d*5+l]for d in range(1,5))/sum(r['M']['Op'][d*5+l]for d in range(1,5))for r in allv])for l in range(5)],full_cross_M_adj_rate83_by_lag=[desc([83*r['M']['C'][l]/r['M']['Op'][l]for r in allv])for l in range(5)])
 return dict(status='LATE_DESCRIPTIVE',gate_weight=0,scope='Within-body spectrum on fixed8EN+8FI per original arm; paired cross surface on same selected blocks. Full-cohort normalized lag profiles separately labeled. No fit or gate.',groups=out)

def main():
 t=time.monotonic();clock('shape_before');keys={tuple(k)for k in load(P/'STREAMS.json')['slow_keys']if k[0]!='PROSE_NULL'};rows=list(stream(G/'surface_rows.jsonl'));by={(r['stream'],r['trial'],r['id']):r for r in rows};saved=[]
 for s,path,isnull in SPECS:
  if isnull:continue
  wanted={k for k in keys if k[0]==s};seen=set()
  for p in stream(path):
   k=(s,p['trial'],p['id'])
   if k not in wanted:continue
   r=by[k];within=[83*sum(a[t]==a[t+d]for a in p['S']for t in range(len(a)-d))/sum(len(a)-d for a in p['S'])for d in range(1,13)];cross=[[83*r['M']['C'][d*5+l]/r['M']['Op'][d*5+l]for l in range(5)]for d in range(7)]
   saved.append(dict(stream=s,arm=p['id'],trial=p['trial'],language=p['language'],within83=within,cross83=cross));seen.add(k)
   if seen==wanted:break
  assert seen==wanted
 z=summarize_shape(saved,rows);save('SURFACE_SHAPE_LATE_DESCRIPTIVE.json',z);save('shape_rows.json',saved,G)
 empty=G/'shape_empty_rebuild';empty.mkdir(exist_ok=True);save('SURFACE_SHAPE_LATE_DESCRIPTIVE.json',summarize_shape(load(G/'shape_rows.json'),list(stream(G/'surface_rows.jsonl'))),empty);assert objsha(load(empty/'SURFACE_SHAPE_LATE_DESCRIPTIVE.json'))==objsha(z)
 save('SHAPE_REBUILD.json',dict(status='PASS',canonical_json=True,gate_weight=0));checkpoint('shape',t,status='DONE',selected_original_blocks=len(saved))
if __name__=='__main__':main()
