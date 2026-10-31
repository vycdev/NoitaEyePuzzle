print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from slow760 import recount
from stage2_760 import SPECS,accept
from detector760 import own_map
from stage1_760 import summarize_ties

def main():
 t=time.monotonic();clock('validation_before');keys={tuple(k)for k in load(P/'STREAMS.json')['slow_keys']};rows=list(stream(G/'surface_rows.jsonl'));by={(r['stream'],r['trial'],r['id']):r for r in rows};receipts=[]
 stored={r['id']:r for r in load(ROOT/'results/marathon38_20261031/EVENTS.json')['cells'].values()}if False else None
 for s,path,isnull in SPECS:
  n=0
  for p in stream(path):
   k=(s,p['trial'],p['id'])
   if k not in keys:continue
   r=by[k];z=recount(p['S'],own_map(p));assert all(z[tag][f]==r[tag][f]for tag in ('raw','M')for f in ('C','Op'))
   hist=collections.Counter(x for b,o in zip(p['S'],OPEN)for x in b[o:]);nn=sum(hist.values());p2=sum(n*n for n in hist.values())/(nn*nn)
   assert p2==r['p2']
   for tag in ('raw','M'):
    for k in range(35):
     assert abs(r[tag]['E'][k]-z[tag]['Op'][k]*p2)<1e-9
     assert abs(r[tag]['A'][k]-(z[tag]['C'][k]-z[tag]['Op'][k]*p2))<1e-9
    indices=[list(range(5)),[d*5+l for d in range(1,5)for l in range(3)],[d*5+l for d in range(1,5)for l in (3,4)],[d*5+l for d in (5,6)for l in range(3)]]
    for name,ix in zip(PR,indices):
     c=sum(z[tag]['C'][k]for k in ix);op=sum(z[tag]['Op'][k]for k in ix);assert r[tag]['primary'][name]['C']==c and r[tag]['primary'][name]['Op']==op
     assert abs(r[tag]['primary'][name]['A']-(c-op*p2))<1e-9
   assert r['within']==sum(a[t]==a[t+d]for a in p['S']for d in range(2,13)for t in range(len(a)-d))
   v=V.event_metrics(p['S']);assert r['zero']['bins']==v['bins']and r['zero']['positions']==v['positions']
   assert r['zero']==zero(p['S'])
   receipts.append(dict(stream=s,trial=p['trial'],id=p['id'],language=p['language'],counts_sha256=objsha(z),d0=r['zero']));n+=1
   if n%16==0:print(json.dumps(dict(stream=s,slow_blocks=n)),flush=True)
  clock(s+'_slow_checkpoint')
 assert len(receipts)==len(keys);save('SLOW_VALIDATION.json',dict(status='PASS',blocks=len(receipts),rows=receipts,d0_reference='Pinned756 event_metrics on same saved block; stored756 EVENTS distribution checked separately.'))
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=True)
 tab=dict(status='FROZEN_PRIMARY',groups=summarize(rows),bin_order='distance-major then lag',d_bins=DB,lag_bins=LB,intervals='Central95/99 empirical nearest-rank; exact distribution-free95 median order-statistic intervals; conditional on saved key/source law.')
 save('SURFACE_TABLES.json',tab,empty);sg=load(P/'SOURCE_GATE.json');g=source_gate(tab['groups']);save('SOURCE_GATE.json',dict(primaries=g,source_light=[p for p in PR if g[p]['source_light']],pass_gate=any(v['source_light']for v in g.values())),empty)
 stage1=load(P/'STAGE1_TABLES.json');stage1['cells']=summarize_ties(list(stream(G/'stage1_rows.jsonl'))+list(stream(G/'stage1_extra_rows.jsonl')));save('STAGE1_TABLES.json',stage1,empty)
 names=['SURFACE_TABLES.json','SOURCE_GATE.json','STAGE1_TABLES.json']
 if (P/'MODEL.json').exists():
  m=fit_power(rows,sg['source_light']);save('MODEL.json',m,empty);power=load(P/'POWER.json');power.update(densities=m['densities'],partial_auc=m['partial_auc'],power_pass=m['power_pass']);save('POWER.json',power,empty);names+=['MODEL.json','POWER.json']
 else:save('POWER.json',load(P/'POWER.json'),empty);names+=['POWER.json']
 eq={n:objsha(load(P/n))==objsha(load(empty/n))for n in names};assert all(eq.values())
 eye=load(P/'EYE_CROSS.json')['evaluation']if(P/'EYE_CROSS.json').exists()else dict(both_out=False,prose_log2_LR=None,map_log2_LR=None,read=False)
 final=finalizer(rows,eye);save('VERDICT.json',final);(P/'VERDICT.txt').write_text(renderer(final));save('VERDICT.json',final,empty);assert renderer(load(empty/'VERDICT.json'))==(P/'VERDICT.txt').read_text()
 save('ALL_TABLES_REBUILD.json',dict(status='PASS',canonical_json=eq,renderer_exact=True,Eye_evaluation='Stored evaluation reused; raw data never reread',sealed_code_unchanged=all(sha(P/n)==h for n,h in load(P/'PRE_COHORT_SEAL.json')['code'].items())))
 checkpoint('validation',t,status='PASS',label=final['label'],raw_eye_opens=final['state']['eye_open_attempts'])
if __name__=='__main__':main()
