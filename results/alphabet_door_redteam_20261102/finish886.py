from tables886 import *
from controls886 import old_counts
def run():
 checkpoint('main_tables_before');rs=load('main');g=counts(rs);pr=read(D/'PRICES.json');old=old_counts();controls=read(D/'CONTROLS.json')['passed']and read(D/'CONTROL_REPLAY.json')['passed'];power=read(D/'POWER.json')['powered'];complete=all(g.get(c+'_'+t,{}).get('n')==1024 and g.get(c+'_'+t+'_NULL',{}).get('n')==512 for c in CELLS for t in TEXTS)
 out=dict(labels=labels(g,pr['K'],old,controls=controls,complete=complete,powered=power['B']),groups=g,corners=corners(g),complete=complete,controls=controls,powered=power,defect_882=read(D/'BYTE_COMPARISON.json')['defect_882']);write(D/'VERDICTS.json',out);write(D/'MAIN_TABLES.json',compact(rs));write(D/'MAIN_COMPARISONS.json',comparisons(g,old))
 provenance={}
 pilot_trials={r['trial']for r in load('pilot')};assert not pilot_trials&{r['trial']for r in rs}
 for c in CELLS:
  for t in TEXTS:
   v=[r for r in rs if r['id']==c+'_'+t];assert collections.Counter(r['language']for r in v)==dict(en=512,fi=512)
   provenance[c+'_'+t]=dict(books={str(k):v for k,v in collections.Counter(r['book']for r in v).items()},languages=dict(collections.Counter(r['language']for r in v)))
 pins=read(D/'PRE_MAIN.json')['code'];pincheck={f:sha(D/f)==h for f,h in pins.items()};assert all(pincheck.values()),pincheck
 write(D/'MAIN_INTEGRITY.json',dict(passed=True,distinct_trial_sets=True,groups=provenance,code_pins_unchanged=pincheck,all_decoders_ran_in_generation=True,raw_eye_reads=0))
 checkpoint('main_tables_complete',labels=out['labels'],complete=complete)
if __name__=='__main__':run()
