from af1161_common import *
clock('stage1_start')
# No unmonitored numerical fallback is authorized by the explicit ps rule.
race=[]
for encoding in ('BITSET','CP'):
 attempts=[]
 for cap in (120,600):
  out=G/f'outputs/control_{encoding}_{cap}.json';run=child('scripts/af1161_controls.py',[encoding,out],cap,f'controls_{encoding}_{cap}')
  o=read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED',reason='Required ps RSS monitor unavailable' if run['returncode']==125 else 'Outer child cap or error')
  attempts.append(dict(cap=cap,result=o,child=run))
  if o['status']=='PASS':break
 race.append(dict(encoding=encoding,attempts=attempts,status=attempts[-1]['result']['status']))
write(R/'CONTROL_RACE1161.json',dict(rows=race,winner=next((r['encoding'] for r in race if r['status']=='PASS'),None),status='NO_FULL_PASS',two_faults=dict(bank_capacity='A single phase/chart is an injective27point image and cannot emit28distinctglyphs (reduced:4labels from a3pointbank).',conflicting_crib='Same label under one injective phase/chart cannot represent two different fixed source letters.'),mutant='Removing global X injectivity permits four distinct labels to share at most three coordinates. Runtime acceptance/rejection replay is CAPPED, not PASS.'))
coord=dict(n=83,maps=[[[x,(a*x+b)%83] for x in range(83)] for a,b in [(2,0),(1,1),(3,7)]],seconds=120)
# Hide coordinates with a fixed uniform permutation; no target content involved.
rng=random.Random(1161000000);names=list(range(83));rng.shuffle(names);coord['maps']=[[[names[u],names[v]] for u,v in edges] for edges in coord['maps']]
inp=G/'inputs/coordinate_control.json';write(inp,coord);attempts=[]
for cap in (120,600):
 coord['seconds']=cap;write(inp,coord);out=G/f'outputs/coordinate_control_{cap}.json';run=child('scripts/af1161_coord.py',[inp,out],cap,f'coordinate_control_{cap}');attempts.append(dict(cap=cap,child=run,status=read(out)['status'] if run['returncode']==0 and out.exists() else 'CAPPED'))
 if attempts[-1]['status']=='SAT':break
write(R/'AFFCOORD_CONTROLS1161.json',dict(status=attempts[-1]['status'],attempts=attempts,hidden_coordinate_seed=1161000000,old_algebra_disclosure='AFFINE_ALGEBRA already excludes three old conditional registered windows. The requested detector18set is not assumed equal to that old14set, so no verdict is transferred.'))
clock('stage1_complete',control_race='CAPPED/CAPPED',numeric_solver_started=False)
checkpoint('stage1 exact chart gauge counting bounds and monitored control caps')
