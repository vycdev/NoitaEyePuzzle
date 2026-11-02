from conditional870 import *
for A in [27,30]:
 p=G/f'conditional_{A}.pickle'
 with p.open('rb') as f:c=pickle.load(f)
 if isinstance(c,Conditional):
  with p.open('wb') as f:pickle.dump(c.__dict__,f)
write(D/'REPAIRS.json',dict(value_repairs=[],non_value_repairs=[dict(utc=utc(),issue='Law-key entry launched before SAMPLER_VALIDATION existed; stopped before key draws; reran after validation passed.'),dict(utc=utc(),issue='Rehearsal entries stopped before key draw because a pickle referred to __main__.Conditional; store plain counter state and cache the loaded counter. Empty failed rehearsal files preserved; identical seed stream yields identical values.')]))
checkpoint('entry_repairs_complete')
