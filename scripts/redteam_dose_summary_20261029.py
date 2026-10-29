import json,statistics
from redteam_detector_20261029 import OUT,save,checkpoint

def main():
 fast=json.load(open(OUT/'STAGE5_FAST.json'));rows=[]
 for w in range(2):
  path=OUT/'generated'/('DOSE_RESULTS_'+str(w)+'.jsonl')
  if path.exists():rows += [json.loads(x) for x in path.read_text().splitlines()]
 extra=OUT/'generated/DOSE_PRIORITY.jsonl'
 if extra.exists():rows += [json.loads(x) for x in extra.read_text().splitlines()]
 unique={};duplicates=[]
 keys=['closures','relations','off_agree','off_fail','status']
 for r in rows:
  k=(r['cell'],r['trial'])
  if k in unique:
   q=unique[k]
   same=all(r['counter'][s]==q['counter'][s] for s in keys)
   duplicates.append(dict(cell=k[0],trial=k[1],same=same))
   assert same
  else:unique[k]=r
 comparisons=[]
 for f in fast:
  k=(f['cell'],f['trial'])
  if k in unique:
   r=unique[k];same=all(f[s]==r[s] for s in ['passages','extras','max_offsets']) and f['relations']==r['counter']['relations'];assert same;comparisons.append(same)
 save('STAGE5_RAW.json',list(unique.values()))
 cells=[]
 for cell in sorted(set(r['cell'] for r in fast)):
  f=[r for r in fast if r['cell']==cell];a=[r for r in unique.values() if r['cell']==cell];good=[r for r in a if r['counter']['status']=='ok'];allgood=len(good)==16
  total=sum(r['passages'] for r in f)
  cells.append(dict(cell=cell,plants=16,fast_complete=len(f),full_attempted=len(a),full_exact=len(good),failures=[dict(trial=r['trial'],status=r['counter']['status'],seconds=r['counter']['seconds']) for r in a if r['counter']['status']!='ok'],passages_mean=statistics.mean(r['passages'] for r in f),passages_median=statistics.median(r['passages'] for r in f),passages_range=[min(r['passages'] for r in f),max(r['passages'] for r in f)],extras_median=statistics.median(r['extras'] for r in f),max_offsets_median=statistics.median(r['max_offsets'] for r in f),relations_mean=statistics.mean(r['relations'] for r in f),relations_per_passage=sum(r['relations'] for r in f)/total if total else None,closures_mean=statistics.mean(r['counter']['closures'] for r in good) if allgood else None,closures_per_passage=sum(r['counter']['closures'] for r in good)/total if total and allgood else None,counter_seconds_spent=sum(r['counter']['seconds'] for r in a),counter_mean_seconds_if_complete=statistics.mean(r['counter']['seconds'] for r in good) if allgood else None,peak_native_rss_bytes=max([r['counter']['peak_rss_bytes'] for r in a] or [0])))
 complete=sum(c['full_exact'] for c in cells)
 save('STAGE5.json',dict(status='complete' if complete==96 else 'partial within 1800-second cap',plants=96,fast_complete=96,full_exact=complete,cells=cells,duplicate_replays=duplicates,fast_vs_native_comparisons=len(comparisons),mismatches=0,eye_closures_per_passage=69/18,eye_relations_per_passage=119/18,qualification='Ratios are pooled counts / pooled passages. Exact closure summaries unavailable for a cell unless all16 complete; no conditioning on completed dense cases. Fast coordinates cover all96.'))
 pilot=json.load(open(OUT/'STAGE2_PILOT.json'));dense=json.load(open(OUT/'DENSE.json'))
 low=pilot['total_counter_seconds']/485
 scenarios=[]
 for name,seconds in [('completed-pilot mixture',low)]+[(x['cell']+' trial0',x['result']['seconds']) for x in dense]:
  scenarios.append(dict(assumption=name,native_seconds_per_packet=seconds,native_CPU_hours_52224=52224*seconds/3600,ideal_wall_hours_6_workers=52224*seconds/3600/6,ideal_wall_hours_2_workers=52224*seconds/3600/2))
 # Completed/capped observed work in the six sampled cells, scaled equally to51cells.
 work=sum(c['counter_seconds_spent'] for c in cells);observed=sum(c['full_attempted'] for c in cells)
 save('PROJECTION.json',dict(catalogue_plants=51*1024,scenarios=scenarios,bracket_observed_attempts=observed,bracket_native_work_seconds=work,bracket_native_work_CPU_hours_scaled_by_51_times1024_over96=work*52224/96/3600,projection_is_lower_bound=complete<96,qualification='Scenario scaling, not a calibrated forecast for51mechanisms. Capped or unattempted packets have unknown exact cost; scaled observed work is a lower-bound scenario and excludes detection, generation, I/O and finite-worker overhead. Other15mechanisms are unmeasured. No full catalogue launched.'))
 checkpoint('stage5_summary_done')
if __name__=='__main__':main()
