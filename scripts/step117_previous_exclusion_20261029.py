import json
from pathlib import Path
p=json.loads(Path('results/tiny_tracker_solver_20261029/generated/PILOT_answers.json').read_text());checks=shifts=0
for z in p:
 k=z['key']
 for text,cipher in zip(z['pt'],z['ct']):
  voices=[[k['n'][0],0,1],[k['n'][1],1,1]];h=k['h'];prev=None
  for t,(a,y) in enumerate(zip(text,cipher)):
   energy=lambda x:sum((amp+1)*(3-min((x-note)%7,(note-x)%7)) for note,age,amp in voices)
   coords=sorted(range(7),key=lambda x:(-energy(x),x));raw=[k['L'][(x+h)%7] for x in coords];filtered=[v for v in raw if v!=prev]
   assert filtered[a]==y and (prev is None or y!=prev)
   if prev is not None:
    checks+=1;shifts+=raw[a]!=filtered[a]
   for v in voices:v[1]+=1
   j=(0 if voices[0][1]>=voices[1][1] else 1) if a==2 else t%2
   voices[j]=[k['n'][a],0,0 if a==2 else 1+a];h=(h+k['s'][a])%7;prev=y
Path('results/tiny_tracker_solver_20261029/PREVIOUS_EXCLUSION_LATE.json').write_text(json.dumps({'checked_noninitial_emissions':checks,'removal_changed_selected_output':shifts,'discrepancies':0,'timing':'after pilot and main; not a prospective pilot control'},indent=2)+'\n')
