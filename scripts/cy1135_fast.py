"""Independent native port of unchanged exact structural metric calculations."""
import cy1135_measure as measure
import cy1135_screen as screen
from cy1135_screen import *
def main():
 clock('native_metrics_controls_before');build();build_detectors();measure.build_fast_metrics();rows=[]
 old=[json.loads(s) for s in (G/'initial2_screen.jsonl').read_text().splitlines()];chosen=[r for r in old if r.get('development')]
 samples=[chosen[i] for i in sorted(set([*range(min(6,len(chosen))),*range(max(0,len(chosen)-6),len(chosen))]))]
 for row in samples:
  for case in range(2):
   pt=read(G/f'answers/development_{case}.json')['plaintext'];ct=native_encode(row['family'],row['mask'],[1,0],pt);fast,_=measure.measures(ct,COPIES);slow,hits=measure._python_measures(ct,COPIES);assert fast==slow==row['development'][case]['metrics'],(row['id'],case,fast,slow);rows.append(dict(id=row['id'],case=case,all_exact_metrics_agree=True))
 # Bothstate shapes and fresh random masks, not only saved prefixes.
 fresh=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];mask=random.Random(1135040000+i).randrange(1<<14);case=i%2;pt=read(G/f'answers/development_{case}.json')['plaintext'];ct=native_encode(family,mask,[1,0],pt);fast,_=measure.measures(ct,COPIES);slow,_=measure._python_measures(ct,COPIES);assert fast==slow;fresh.append(dict(case=i,family=family,mask=mask,all_exact_metrics_agree=True))
 write(R/'NATIVE_METRICS_CONTROLS1135.json',dict(status='PASS',saved_full_metric_replays=rows,fresh_full_metric_replays=fresh,disagreements=0,old_frozen_detector_and_independent_detector_agree=True,semantics='Native port exhausts exactly the same detected spans, merged geometry, canonical closed words and partial-arrow noncommutation comparisons. All counts are exact; no threshold or source changes.',preserved_partial_runs=[pin(G/'initial_screen.jsonl'),pin(G/'initial2_screen.jsonl')],Eye_reads=0))
 write(R/'NATIVE_METRICS_FREEZE1135.json',dict(before_restarted_production=True,original_freeze=pin(R/'ADMISSION_FREEZE1135.json'),controls=pin(R/'NATIVE_METRICS_CONTROLS1135.json'),code=[pin(ROOT/p) for p in ['scripts/cy1135_metrics.cpp','scripts/cy1135_measure.py','scripts/cy1135_fast.py','scripts/rt1065_native.cpp']],reason='Geometry memoization preserved semantics but not the required throughput on the observed variety. Native exact port replaces Python loops before production restart; both partial outputs remain preserved with zero whole-grammar exclusion claim.',Eye_reads=0))
 checkpoint('stage2 native exact structural metrics qualify against36Python records before restart')
 screen.build_detectors=lambda:measure.build_fast_metrics()
 screen.measures=measure.measures
 screen.run('INITIAL3')
if __name__=='__main__':main()
