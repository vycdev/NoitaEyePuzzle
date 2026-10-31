print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
if(pathlib.Path(__file__).resolve().parent/'HOLD_FOR_S2_REPAIR').exists()and os.environ.get('RUN760_REPAIRED_CONTROLLER')!='1':
 print('DEFERRED_FOR_REPORT_ONLY_S2_REPAIR; no Eye read or scientific change',flush=True);sys.exit(0)
from common760 import *

def tables(stage1,surface_rows):
 matched={}
 for cell in sorted({r['cell']for r in stage1 if r['matched']}):
  v=[r for r in stage1 if r['cell']==cell and r['matched']]
  matched[cell]=dict(n=len(v),true_share=desc([r['true_share']for r in v if r['true_share']is not None]),event_count=desc([r['events']for r in v]),categories={n:dict(total=desc([sum(r[n]['C'])for r in v]),pooled_total=sum(sum(r[n]['C'])for r in v),last33_64_event_bin=desc([r[n]['C'][4]for r in v]))for n in ('delimiter_tie','other_tie','unequal')},delimiter_share=desc([r['delimiter_share']for r in v if r['delimiter_share']is not None]))
 prim={}
 for s,a,lang in sorted({(r['stream'],r['arm'],l)for r in surface_rows for l in ('all',r['language'])}):
  v=[r for r in surface_rows if r['stream']==s and r['arm']==a and(lang=='all'or r['language']==lang)]
  prim[f'{s}/{a}/{lang}']={p:{tag:{f:desc([r[tag]['primary'][p][f]for r in v])for f in ('C','Op','E','A')}for tag in ('raw','M')}for p in PR}
 machine={}
 for m in sorted({r['machine']for r in stage1}):
  v=[r for r in stage1 if r['machine']==m];machine[m]=dict(n=len(v),unequal_S2=desc([r['S2_raw_unequal']for r in v]),unequal_lastbin=desc([r['unequal']['C'][4]for r in v]),max_unequal_S2=max(r['S2_raw_unequal']for r in v),max_unequal_lastbin=max(r['unequal']['C'][4]for r in v),max_unequal_allbins=max(sum(r['unequal']['C'])for r in v))
 return dict(status='LATE_DESCRIPTIVE',gate_weight=0,matched_cells=matched,machine_unequal=machine,primary_counts=prim,reason='Adds report-only C/Op/E intervals and FRAME matched delimiter decomposition to already frozen counts. No choices affect source/power/Eye labels.')

def main():
 t=time.monotonic();clock('late_descriptive_before');rows=list(stream(G/'surface_rows.jsonl'));s1=list(stream(G/'stage1_rows.jsonl'))+list(stream(G/'stage1_extra_rows.jsonl'));z=tables(s1,rows);save('LATE_DESCRIPTIVE.json',z)
 # Stored756 aggregate event tables provide an independent historical receipt.
 stored=load(ROOT/'results/marathon38_20261031/EVENTS.json')['cells'];checks={}
 for m in ('K0','R_6_3','IRREG_R6_3'):
  v=[r for r in rows if r['stream']=='MAP'and r['arm']==m];q=[V.qs([r['zero']['bins'][k]for r in v])for k in range(5)]
  assert all(q[k]==stored[m]['bins'][k]['quantiles']for k in range(5));checks[m]=dict(n=len(v),all_five_bins_match=True)
 save('STORED_756_EVENTS_REPLAY.json',dict(status='PASS',groups=checks,receipt_sha256=sha(ROOT/'results/marathon38_20261031/EVENTS.json'),scope='Every saved MAP original matches all five stored756 event-bin distributions; balanced selected blocks separately check the actual counter.'))
 empty=G/'late_empty_rebuild';empty.mkdir(exist_ok=True);save('LATE_DESCRIPTIVE.json',tables(list(stream(G/'stage1_rows.jsonl')),list(stream(G/'surface_rows.jsonl'))),empty);assert objsha(load(empty/'LATE_DESCRIPTIVE.json'))==objsha(z)
 save('LATE_REBUILD.json',dict(status='PASS',canonical_json=True,gate_weight=0));checkpoint('late_descriptive',t,status='DONE')
if __name__=='__main__':main()
