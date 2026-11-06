"""Every actual committed small-key Eye death, not just the COUNTsample."""
from rc1140_count import *
def main():
 clock('stage4_historical_horizon_before');build();eye=read(G/'inputs/EYE_INPUT1140.json')['ciphertext'];designs=[('DECK',r['mask'],'1135') for r in read(R35/'SCREEN_INITIAL_COMPLETE_1135.json')['survivors']];designs += [('1130',m,'1130') for m in RJMOD['MODELS'] if m!='PREFIX_FOLD'];designs += [('1131/1133','SINGLETON_CLOCK','1131'),('1131/1133','EDGE_ROTORS','1133')];designs += [('1137',r['design'],'1137') for r in read(R95/'KILL_TABLE1137.json')['rows'] if r['screen']=='EYE_FULL_DOMAIN'];records=[];op=G/'historical_horizon_rows.jsonl';op.write_text('');t0=time.monotonic()
 for i,(cls,model,step) in enumerate(designs):
  actual=hist(cls,model,eye[0][:49]);assert actual['first_death'] is not None
  # This companion conditions on the nine Eye-derived admission cells.
  rng=random.Random(1140220000+i);tail=eye[0][:9]+[rng.randrange(83) for _ in range(40)];random_tail=hist(cls,model,tail);r=dict(step=step,cls=cls,model=model,first_death=actual['first_death'],fixed9_random_tail_death=random_tail['first_death'],seed=1140220000+i);records.append(r)
  with op.open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
  if (i+1)%500==0:print('HISTORICAL',i+1,len(designs),round(time.monotonic()-t0,1),flush=True)
 atlas=read(R35/'ORDERED_CORE_ATLAS1135.json');counts=collections.Counter()
 for r in atlas['cores']:counts[max(t for b,t,g in r['cells'])]+=r['models']
 grouped={s:dict(designs=sum(r['step']==s for r in records),Eye=summary([r['first_death'] for r in records if r['step']==s]),fixed9_random_tail=summary([r['fixed9_random_tail_death'] for r in records if r['step']==s])) for s in sorted({r['step'] for r in records})}
 write(R/'ALL_COMMITTED_HORIZONS1140.json',dict(status='COMPLETE',actual_historical_Eye_designs=len(designs),by_step=grouped,atlas_unique_cores=154,atlas_model_deaths=3275,atlas_weighted_last_clock_histogram=dict(sorted(counts.items())),atlas_max_clock=max(counts),task_premise_correction='The committed atlas extends to clock14, not clock10.51model deaths have last core clock13and2have clock14. Full ordered prefix length and deletion-minimal atom count are distinct quantities.',details=pin(op),not_a_regrade_of_COUNT=True,selection_caution='All3275historical1135Eye-designs were selected for surviving the very same Eye-derived9cellprefix. Comparing that selected cohort to fresh unconditioned random strings would manufacture late Eye horizons. The fixed9random-tail companion shows the conditioning explicitly and is an additional diagnostic, not new independent Eye evidence.'))
 clock('stage4_historical_horizon_complete',designs=len(designs));checkpoint('stage4 every historical small-key Eye death horizon and atlasclock14correction')
if __name__=='__main__':main()
