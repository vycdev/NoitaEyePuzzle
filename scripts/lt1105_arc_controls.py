"""Synthetic support oracle and exposed timing for clock-domain propagation."""
from lt1105_arc import *
from lt1105_independent import schedule_domains

def main():
 clock('arc_controls_before');rng=random.Random(1105010550);rows=[]
 for i in range(12):
  m=member((0,1),(i%2,),7,2);m['switch']=2+i%2;pt=[[rng.randrange(2) for _ in range(4)] for _ in range(2)];sig=list(range(7));rng.shuffle(sig);ct=encode(m,pt,sig)
  if i%3==2:ct[0][1]=ct[0][0]
  supports={y:set() for row in ct for y in row};count=0
  for bits in itertools.product([0,1],repeat=8):
   dd=schedule_domains(m,ct,[bits[:4],bits[4:]])
   if all(dd.values()):
    count+=1
    for y,v in dd.items():supports[y]|=v
  o=propagate(m,ct)
  assert (o['status']!='DEAD' or count==0) and all(v<=o['domains'][y] for y,v in supports.items())
  rows.append(dict(i=i,exact_schedules=count,propagation=o['status'],passes=o['passes'],no_true_support_removed=True))
 write(R/'ARC_CONTROLS1105.json',dict(status='PASS',rows=rows,exhaustive_binary_schedules=12*256));pilot=[]
 for i,c in enumerate(read(G/'pilot_cases.json')):
  m=next(m for m in read(G/'retained_members.json') if m['name']==c['true_member'])
  for kind in ['plant','null']:
   ct=read(ROOT/c[kind]['path'])['ciphertext'];o=propagate(m,ct,cap=15)
   if kind=='plant':
    positions={y:x for x,y in enumerate(c['naming'])};assert all(positions[y] in v for y,v in o['domains'].items()) and o['status']!='DEAD'
   p=G/f'outputs/arc_pilot_{i}_{kind}.json';write(p,o|dict(domains={str(y):sorted(v) for y,v in o['domains'].items()}));pilot.append(dict(case=i,kind=kind,status=o['status'],seconds=o['seconds'],passes=o['passes'],domain_size=sum(map(len,o['domains'].values())),artifact=pin(p)));print(i,kind,o['status'],o['seconds'],o['passes'],sum(map(len,o['domains'].values())),flush=True)
 write(R/'ARC_PILOT1105.json',dict(cases=pilot,Eye_access=False,recovery_price_unchanged=True));clock('arc_controls_complete');checkpoint('pre-Eye clock propagation soundness exhaustive support checks and exposed timing')
if __name__=='__main__':main()
