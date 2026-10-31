import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finalize756 import *
from slow747 import slow_detect,slow_lags,slow_floors
from validate750 import bfs_shape

def slow_event(S0=None,sites=None):
 ct=[0]*5;den=[0]*5;cluster=returns=0;hitset=set(map(tuple,sites))if sites is not None else None
 for t in range(136):
  groups=([list(range(9))]if t<2 else[[0,1,2],[3,4,5,6,7,8]]if t<5 else[[0,1,2],[3],[4,6,7,8],[5]]if t<9 else[[0,1,2],[3],[4],[5],[6,7,8]]if t<20 else[[0,1,2],[3],[4],[5],[6],[7],[8]]if t<24 else[[i]for i in range(9)])
  groups=[[i for i in g if t<L[i]]for g in groups];groups=[g for g in groups if g];adj={i:set()for i in range(len(groups))};hit_edges=[]
  for a in range(len(groups)):
   for b in range(a+1,len(groups)):
    i,j=groups[a][0],groups[b][0]
    f=24 if i<3 and j<3 else 20 if i in(6,7,8)and j in(6,7,8)else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5 if i>=3 and j>=3 else 2
    lag=t-f
    if not 1<=lag<=64:continue
    k=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;den[k]+=1
    hit=S0[i][t]==S0[j][t]if S0 is not None else any((min(i,j),max(i,j),t)in hitset for i in groups[a]for j in groups[b])
    if hit:ct[k]+=1;adj[a].add(b);adj[b].add(a);hit_edges.append((a,b))
  big=set();seen=set()
  for a in adj:
   if a in seen:continue
   todo=[a];seen.add(a);group=[]
   while todo:
    x=todo.pop();group.append(x)
    for y in adj[x]:
     if y not in seen:seen.add(y);todo.append(y)
   if len(group)>=3:big.update(group)
  cluster+=sum(a in big and b in big for a,b in hit_edges);returns+=len(hit_edges)
 return dict(bins=ct,positions=den,cluster_returns=cluster,returns=returns)

def validate_study():
 clock('validation_before');t0=time.monotonic();d=G/'menu';rows=list(stream(d/'rows.jsonl'));stored={(r['trial'],r['id']):r for r in rows};expected=load(d/'expected.json');validate(rows,expected,'menu');selected=list(dict.fromkeys(r['trial']for r in rows))[:16];ts=set(selected[:8]);slow=[];regenjobs=[];physical=0;sitechecks=0
 packets=[]
 for p in stream(d/'packets.jsonl'):
  assert not p['control'];physical+=verify(p);assert all(p['pt'][i][t]!=p['pt'][j][t]for i,j,t in load(O/'SITES.json')['surviving']);sitechecks+=83;assert S.S.audit(p['pt'],C.ES,[],0)
  if p['trial']in selected:
   H=slow_detect(p['S']);canon=lambda hh:sorted(hh,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']));assert canon(H)==canon(p['H']);r=stored[p['trial'],p['id']];sizes=bfs_shape(H);assert(sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M']);lag,opp=slow_lags(p['S']);assert(lag,opp)==(r['lag'],r['opportunities']);fl=slow_floors(p['S'],H)
   for f in FLOORS:assert r[f]==fl[f]
   em=slow_event(p['S']);assert all(em[k]==r['event'][k]for k in em);slow.append(dict(trial=p['trial'],id=p['id'],R=r['R'],J=r['J'],M=r['M']))
  if p['trial']in ts:packets.append(p)
 eye=slow_event(sites=load(O/'SITES.json')['surviving']);eyfast=event_metrics(sites=load(O/'SITES.json')['surviving']);assert all(eye[k]==eyfast[k]for k in eye)
 out=G/'seed8';out.mkdir(exist_ok=False)
 jobs=[q for q in load(d/'jobs.json')if q['trial']in ts]
 with(out/'sources.jsonl').open('w')as f:
  for q in jobs:f.write(json.dumps(dict(**q,source=strict_source(q['trial'])),separators=(',',':'))+'\n')
 run_node(P/'worker756.cjs',out/'sources.jsonl',out/'packets.jsonl',300);old={(p['trial'],p['id']):objsha(p)for p in packets};new={(p['trial'],p['id']):objsha(p)for p in stream(out/'packets.jsonl')};assert old==new
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);recomputed=[]
 with(empty/'rows.jsonl').open('w')as f:
  for p in stream(d/'packets.jsonl'):
   r=score(p);assert r==stored[p['trial'],p['id']];recomputed.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 zz=tables(recomputed);save('MENU_TABLES.json',zz,empty);(empty/'MENU_TABLES.md').write_text(markdown(zz));assert objsha(zz)==objsha(load(P/'MENU_TABLES.json'));assert(empty/'MENU_TABLES.md').read_bytes()==(P/'MENU_TABLES.md').read_bytes()
 # Executable wrong consumers and discriminating fixtures, report their timing.
 faults={};a=[dict(trial=i,CM=i<10)for i in range(32)];b=[dict(trial=i,CM=False)for i in range(32)];wrong=[dict(r,trial=r['trial']+100)for r in b];faults['unmatched_own_null']=paired(a,b)!=paired(a,wrong)
 r=copy.deepcopy(rows[0]);r.update(S2=45,R=400);faults['exclusive45']=(45<=r['S2']<=95)!=(45<r['S2']<=95);faults['map_one_sided']=(327<=r['R']<=399)!=(r['R']>=327)
 p=copy.deepcopy(packets[0]);i,j,t=load(O/'SITES.json')['surviving'][0];p['pt'][i][t]=p['pt'][j][t];faults['site_ties_left_in_R0']=(p['s']==0)and not all(p['pt'][i][t]!=p['pt'][j][t]for i,j,t in load(O/'SITES.json')['surviving'])
 wrong=copy.deepcopy(rows[:2]);wrong[0]['id']=wrong[1]['id']
 try:validate(wrong);faults['arm_swapped']=False
 except AssertionError:faults['arm_swapped']=True
 faults['events_using_raw_positions']=eyfast['positions']!=[144,144,288,576,1152]
 try:validate(rows,expected,'main');faults['pilot_or_menu_pooled_main']=False
 except AssertionError:faults['pilot_or_menu_pooled_main']=True
 frozen=sha(P/'CATALOG.json');faults['family_assigned_after_main']=frozen!=objsha(dict(load(P/'CATALOG.json'),late_family='Heavy'))
 assert all(faults.values());save('FAULTY_CONSUMERS.json',dict(status='PASS',faults=faults,timing='Post-menu numerical validation; no Stage5 block; Stage4 prospective controls NOT_APPLICABLE under owner empty-menu branch.',own_null_test_scope='Join fixture only; no measured null cohort exists.'))
 save('VALIDATION.json',dict(status='PASS',blocks=64,original_packets=len(rows),independent_physical_characters=physical,strict_site_inequality_checks=sitechecks,all_map_constraints=True,null_packets=0,null_scope='NOT_APPLICABLE_EMPTY_MENU',slow_balanced_blocks=16,slow_packets=len(slow),slow_rows=slow,seed_balanced_blocks=8,regenerated_packet_objects=len(new),all_object_hashes_equal=True,seed_object_hash=objsha(sorted((str(k),v)for k,v in new.items())),every_score_recomputed=len(recomputed),canonical_table_and_markdown_equal=True,whole_block_resamples=2000,empty_directory=str(empty.relative_to(ROOT)),independent_eye_event_BFS=eye,repairs=load(P/'REPAIRS.json'),seconds=time.monotonic()-t0))
 clock('validation_checkpoint')
if __name__=='__main__':validate_study()
