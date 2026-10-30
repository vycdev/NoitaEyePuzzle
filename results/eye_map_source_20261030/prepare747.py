from common747 import *
import shutil,subprocess
clock('stage1_construction_before')
save('START.json',dict(utc=START.isoformat(),deadline=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserve_seconds=1500,max_workers=2,namespace=747000000,python=PY,clock='UTC elapsed conservatively charged as awake; owner says Mac never sleeps'))
old=ROOT/'results/source_budget_dose_20261030';records=[]
for r in load(old/'AUTHENTICATION.json')['files']:
 src=ROOT/r['path']
 if src.is_relative_to(old) and ('generated/closure/' in r['path'] or 'generated/public/' in r['path']):
  assert src.stat().st_size==r['bytes'] and sha(src)==r['sha256'],str(src)
  dst=P/src.relative_to(old);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);records.append(pin(dst))
for n in ('machine740.cjs',):
 shutil.copyfile(old/n,P/n);records.append(dict(**pin(P/n),original=pin(old/n)))
for n,src in [('machines701.cjs',ROOT/'results/content_clock_dose_v2_20261030/machines701.cjs'),('machines739.cjs',ROOT/'results/frame_amplitude_dose_20261030/machines739.cjs')]:
 shutil.copyfile(src,P/n);records.append(dict(**pin(P/n),original=pin(src)))
shutil.copyfile(ROOT/'results/sparse_reader_dose_20261030/physical740.py',P/'physical747.py')
save('AUTHENTICATION.json',dict(status='PASS',files=records,excluded=['raw Eye','scratch','steps744/746 notes/results','repeat_map_delay_tension/generated','r63_held_out_card/generated']))
ps=load(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']
maps=load(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');assert [{k:h[k] for k in ps[0]} for h in maps]==ps
for z,h in enumerate(ps):h['id']=f'P{z+1:02d}'
es=edges(ps);u=graph(es,True);conflicts=[]
for i,j in itertools.combinations(range(9),2):
 t=fork(i,j)
 if u.root(OFF[i]+t)==u.root(OFF[j]+t):conflicts.append(dict(i=i,j=j,t=t))
# Frozen conflict correction: minimum number of individual alignment edges by exact
# increasing-cardinality combinations, lexicographic passage ID / local position.
# It is only entered for a contradiction; no content or cipher objective is used.
removed=[]
if conflicts:
 for n in range(1,len(es)+1):
  found=False
  for ix in itertools.combinations(range(len(es)),n):
   uu=graph([e for k,e in enumerate(es) if k not in ix],True)
   if all(uu.root(OFF[i]+fork(i,j))!=uu.root(OFF[j]+fork(i,j)) for i,j in itertools.combinations(range(9),2)):
    removed=list(ix);found=True;break
  if found:break
 es=[e for k,e in enumerate(es) if k not in removed]
same_clock=[]
for g in graph(es).groups():
 for a,b in itertools.combinations(g,2):
  ia=max(i for i in range(9) if OFF[i]<=a);ib=max(i for i in range(9) if OFF[i]<=b)
  if ia!=ib and a-OFF[ia]==b-OFF[ib]:same_clock.append([ia,ib,a-OFF[ia]])
nodes=set(x for e in es for x in e);absent=[NAMES[i] for i in range(9) if not any(OFF[i]<=x<OFF[i]+L[i] for x in nodes)]
offsets=collections.Counter(h['offset'] for h in ps);facts=dict(passages=len(ps),offsets=dict(sorted(offsets.items())),lengths=dict(sorted(collections.Counter(h['length'] for h in ps).items())),same_clock_ties=same_clock,absent_bodies=absent,**shape(es))
save('MAP_AUDIT.json',dict(status='MAP_CONFLICT' if conflicts else 'PASS',conflicts=conflicts,removed_edge_indices=removed,frozen_rule='minimum edge deletions; cardinality then lexicographic P-ID/local position',facts=facts,lead_differences=['Offsets: actual 1×4, -2×3, 12×2, 10×2, 3×2, -25/5/40/9/-1×1; lead list accounts for only16 of18 passages.'] if dict(offsets)!={1:4,-2:3,12:1,10:1,3:2,-25:1,5:1,40:1,9:1,-1:1} else []))
input_packet=dict(lengths=L,open=OPEN,names=NAMES,passages=ps,edges=es,opening_arity=load(ROOT/'results/coded_input_deck_20261030/OPENING_ARITY.json'),fork_pairs=[[i,j,fork(i,j)] for i,j in itertools.combinations(range(9),2)])
save('INPUT.json',input_packet)
save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
save('PROTOCOL.json',dict(scope='All design numbers exposed; conditional on passage map being plaintext equality. No evidence for map truth; letter-level text, not grammar. No Eye key or machine parameter fitting.',stage_limits_minutes=[50,40,25,60,20],delivery_reserve_minutes=25,machines=MACHINES,main_machines=MAIN,dials=DIALS,placement='Primary weighted PROPORTIONAL; report-only UNIFORM. Sequential run proposals length6..20 with weighted pair selection among free feasible runs, no shared body sites between runs, bounded deterministic retries. Saturation changes realized pair shares, which are reported. Runs may lie beyond S2 horizon; no clock relocation to tune S2.',sampler=dict(order=3,sweeps=32,scan='ascending minimum absolute node per equality class',smoothing='hierarchical count+10 times lower-order conditional',initialization='per-class uniform legal letters; sequential Gibbs annealing not used',forks='hard inequality',redraw='reject accidental equal same-clock runs>=24 intersecting an added run; deterministic whole-source redraw max32; exact realized direct same-clock pairs'),source_control=dict(n=128,rule='no-tie Gibbs versus independently drawn public windows, openings only; K0 S2 median difference<=6 and E8<=.05; one fixed generator repair allowed',uniform='letter/order2 divergence should exceed Gibbs'),selection='per machine PROPORTIONAL feasible medianS2>=45 closest66, tie smaller dial',CM='Unmodified661 five floors, zero doubles inherited corner, 45<=S2<=95, occupancy1-4<=6/144 and5-8>=8/144;327<=R<=399 and100<=J<=122; no M bound',instrument='128 fresh s0 blocks K0 J > R_6_3 J exact one-sided paired sign p<.01',main_n=1024,main_null_n=512,shrink=[512,256],pilot_n=128,pilot_null_n=32,labels=LABELS,robustness='direct edge matching and drop largest3 passage lengths; ties ordered ID, 256blocks K0/IRREG',prediction={m:dict(J_retention='K0 highest; delayed arms lower after first3 letters; FRAME_PRODUCT potentially conditional on close',S2='rises with realized sharing; weighted pair saturation may keep it below45',E8='not calibrated; report by language',CM='possibly rare from accidental detector edges and fixed short-run geometry') for m in MACHINES}))
clock('stage1_construction_checkpoint')
print(json.dumps(facts))
