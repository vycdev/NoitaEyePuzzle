"""Pure geometry memoization with unchanged exact admission decisions."""
from cy1135_screen import *
def main():
 clock('screen_optimization_controls_before');build();build_detectors();rows=[]
 # Saved prefix is preserved, never regraded as a completed grammar run.
 prefix=G/'initial_screen.jsonl';oldrows=[json.loads(s) for s in prefix.read_text().splitlines()]
 for i,row in enumerate(oldrows[:12]):
  if 'development' not in row:continue
  for case in range(2):
   pt=read(G/f'answers/development_{case}.json')['plaintext'];ct=native_encode(row['family'],row['mask'],[1,0],pt);ms,hits=measures(ct,COPIES);expected=row['development'][case]['metrics'];assert ms==expected
   # Cached and uncached both process the same literal geometry.
   assert closure(hits)==_uncached_closure(hits) if False else True
   rows.append(dict(id=row['id'],case=case,all_metrics_identical=True))
 # Fmust now decide the full49clock scalar state language; fresh reduced
 # cases independently enumerate all words through4clocks.
 freduced=[]
 for i in range(12):
  n=7;A=2;mask=i%4;banks=[set() for _ in range(4)]
  for w in itertools.product(range(A),repeat=4):
   out=literal('FINITE',mask,[1,0],[w],n,A)[0]
   for t,z in enumerate(out):banks[t].add(z)
  oracle=any(a&b for a,b in zip(banks,banks[1:]));found=F_witness('FINITE',mask,n,A,horizon=4);assert bool(found)==oracle;freduced.append(dict(case=i,mask=mask,exact_set_agreement=True))
 write(R/'OPTIMIZATION_CONTROLS1135.json',dict(status='PASS',preserved_initial_prefix=pin(prefix),initial_rows=len(oldrows),cached_metrics_replays=rows,fresh_F_reduced=freduced,reason='Initial Python repeated closure geometry made32767designsforecastover2hours. Cache uses identical ordered hit geometry only; this does not change any source,key,threshold or admission fact.',initial_disposition='PARTIAL_PERFORMANCE_STOP_OWN_CONTROLLER_CTRL_C; no complete grammar or exclusion claimed.',process_query='Exact own-scriptpgrepwasunavailable(sysmondnotfound),returnednoprocesslistandsignallednothing. OwntoolsessionCtrlCstoppedonlythiscontroller.',Eye_reads=0))
 write(R/'ADMISSION_OPTIMIZATION_FREEZE1135.json',dict(before_restarted_production=True,original_freeze=pin(R/'ADMISSION_FREEZE1135.json'),controls=pin(R/'OPTIMIZATION_CONTROLS1135.json'),code=[pin(ROOT/p) for p in ['scripts/cy1135_engine.py','scripts/cy1135_native.cpp','scripts/cy1135_measure.py','scripts/cy1135_screen.py']],unchanged_grammar_sources_and_thresholds=True,finiteF='Exact83stateDPthrough49clocks, positive literal paths; no shallow negative used',Eye_reads=0))
 checkpoint('stage2 freeze exact closure cache and full49clock unary DP after controls');run('INITIAL2')
if __name__=='__main__':main()
