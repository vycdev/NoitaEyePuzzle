#!/usr/bin/env python3
import itertools,json,pathlib,time,subprocess,sys
import census648 as C
from gates648 import fixture,gates,test
G=C.G
start=time.monotonic(); out={};test();out['basic_gate_fixtures']='PASS'
# Independently enumerate all short binary bodies, including empty and no-divergence.
for n in range(7):
 for m in range(7):
  for a in itertools.product(range(2),repeat=n):
   for b in itertools.product(range(2),repeat=m):
    assert C.pair_events([a,b])==C.boolean_lags([a,b])
a,b=C.pair_events([[0,1,2,3],[0,9,2,5]])
assert a[:4]==[1,0,0,0] and b[:4]==[1,1,0,0]
out['short_binary_pairs_and_hand_lag']='PASS'
# Full consumer with two finite tables, actual missing/empty/failure/budget branches.
def fake(t,arm,j,r):
 z=fixture(passages=18 if j else 17,S2=45 if r else 44);z.update(gates(z));z.update(trial=t,id=arm,language='en',book={'id':1400,'language':'en'});return z
rows=[]
for t,(j,r) in enumerate([(1,1),(1,0),(0,1),(0,0)]):
 for arm in C.ARMS:rows.append(fake(t,arm,j,r))
x=C.writer(rows,G/'control_success');assert x['status']=='success'
assert C.writer([],G/'control_empty')['summary']['block_count']==0
assert C.writer(rows[:-1],G/'control_missing')['status']=='MISSING_OR_INVALID'
assert C.writer(rows,G/'control_failed',control_ok=False)['status']=='FAILED_CONTROL'
assert C.writer(rows,G/'control_budget',budget_ok=False)['status']=='BUDGET_STOP'
# Two full-shaped serialized instruments, with matching J/R marginals and different C.
def plant(mode):
 data=[]
 for t in range(512):
  j=t%4<2;r=(t%4 in (0,2)) if mode==0 else (t%4>=2)
  for arm in C.ARMS:data.append(fake(t,arm,j,r))
 return data
p,q=plant(0),plant(1)
for data,name in ((p,'plant0'),(q,'plant1')):
 f=G/(name+'.json');f.write_text(json.dumps(data)); C.writer(json.loads(f.read_text()),G/name)
p0=C.summarize(p)['strata']['all:R_6_3'];p1=C.summarize(q)['strata']['all:R_6_3']
assert (p0['counts']['J5'],p0['counts']['R'],p0['counts']['C5'])==(256,256,128)
assert (p1['counts']['J5'],p1['counts']['R'],p1['counts']['C5'])==(256,256,0)
assert p0['C5_given_J5']=={'numerator':128,'denominator':256,'rate':.5} and p1['C5_given_R']['rate']==0
# Genuine semantic fault implementations are confronted with fixtures.
assert C.pair_events([[0,1,2,3],[0,9,2,5]])[0][0]!=int(1==9) # wrong-lag
assert sum(not gates(fixture(S2=44,early_hits=7,late_hits=7))[k] for k in C.GATES)==3 # overlapping, sequential attribution loses two
assert p0['C5_given_J5']['denominator']!=len(p)
assert not gates(fixture(triangle_failures=1))['J5'] and not gates(fixture(closure_status='UNKNOWN'))['J5']
assert gates(fixture(max_offsets=3))['J5'] and not gates(fixture(max_offsets=3))['J6']
# Actual consumer role swap with asymmetric J, R and C transitions.
rr=[]
for t in range(4):
 for arm in C.ARMS:
  j=(t in (0,2)) if arm=='R_6_3' else (t==1);r=(t in (0,2,3)) if arm=='R_6_3' else (t==1)
  rr.append(fake(t,arm,j,r))
a=C.writer(rr,G/'role_forward')['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
for v in rr:
 if v['id']=='R_6_3':v['id']='R_6_3_NULL'
 elif v['id']=='R_6_3_NULL':v['id']='R_6_3'
b=C.writer(rr,G/'role_reverse')['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
for k in ('J5','R','C5'):assert a[k]==[b[k][0],b[k][2],b[k][1],b[k][3]]
out['consumer_fixture_role_failure_and_budget']='PASS'
# Select exposed real corner and noncorner from saved scores, deterministically.
scores={}
path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation/scores.jsonl')
with path.open() as f:
 for line in f:
  z=json.loads(line)
  if z['id']=='R_6_3':scores[z['trial']]=z
corners=sorted(t for t,z in scores.items() if z['group_corner']);non=sorted(t for t,z in scores.items() if not z['group_corner'])
chosen=[corners[0],non[0]];packets=[p for p in C.load_selected() if p['trial'] in chosen];assert len(packets)==6
for t in chosen:
 by={p['id']:p for p in packets if p['trial']==t}
 for arm in ('K0','R_6_3'):
  p=by[arm]
  for pt,ct in zip(p['pt'],p['S']):assert C.codec(p['key'],pt)==ct and C.codec(p['key'],ct,True)==pt
 C.null_checks(by['R_6_3'],by['R_6_3_NULL'])
 for p in by.values():
  own=C.measure(p)
  if p['id']=='R_6_3':assert own['C5']==scores[t]['group_corner']
# Shared canonical discovery of both actual fixture blocks.
src=G/'control_packets.jsonl';dst=G/'control_discovery.jsonl'
src.write_text(''.join(json.dumps(p)+'\n' for p in packets))
if dst.exists():dst.unlink()
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C.ROOT/'discover648.cjs'),str(src),str(dst)],check=True)
found={(r['trial'],r['id']):r['H'] for r in map(json.loads,dst.read_text().splitlines())}
assert all(found[p['trial'],p['id']]==p['H'] for p in packets)
out['actual_corner_noncorner']={'trials':chosen,'carriers':6,'physical_original_characters':4*1027,'nulls':2,'canonical_discovery':'PASS'}
out['elapsed_seconds']=time.monotonic()-start
(C.ROOT/'CONTROLS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
