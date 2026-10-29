"""Post-seal distinctness audit and supplemental measurement fixtures; no gate credit."""
from census import *
clock('post-seal fixture distinctness audit before');items=[];initial=[];supplement=[]
for i in range(32):
 rng=random.Random(249500000+i);seq=[]
 for j in range(9):
  a=[0,1,2,j+3]+[rng.randrange(83) for _ in range(65)]
  if i%4==0:a[4:]=[j+10]*65
  elif i%4==1:a[4:12]=[7]*8
  elif i%4==2:a[12:36]=[8]*24
  else:a[4:36]=[9 if t%2 else j+10 for t in range(32)]
  seq.append(a)
 initial.append(hashlib.sha256(json.dumps(seq).encode()).hexdigest())
 fixed=[x[:] for x in seq]
 if i%4==0:
  for j,a in enumerate(fixed):a[4:]=[j+10+i]*65
 supplement.append(hashlib.sha256(json.dumps(fixed).encode()).hexdigest())
 s=stats249.recount(fixed);c,o=counter.pool(counter.count_packet(fixed));l,lo=ind.independent_lags(fixed)
 assert c==s['bins'] and o==s['bin_opportunities'] and l==s['lag_counts'] and lo==s['opportunities']
 items.append(dict(index=i,sha256=supplement[-1],S2=s['S2'],E8=s['E8']))
assert len(set(initial))==25 and len(set(supplement))==32
save('POST_FREEZE_FIXTURE_DISTINCTNESS.json',dict(status='PRE-DRAW REQUIREMENT NOT MET',initial_fixtures=32,initial_distinct_patterns=25,duplicate_reason='Eight zero-return fixtures had identical generated sequences; they count as one distinct pattern.',supplemental_distinct_patterns=32,supplemental_independent_recount='PASS',supplemental_cases=items,scope='Discovered after main seal. Supplemental checks do not retroactively satisfy the required pre-draw 32-distinct-fixture gate; original receipt and sealed data preserved.'))
clock('post-seal fixture distinctness audit checkpoint')
