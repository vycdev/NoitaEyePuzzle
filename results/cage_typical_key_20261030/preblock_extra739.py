"""Additional full report/validation rehearsal, run before any natural packet."""
from controls739 import *
from analysis739 import aggregate,table,extended
from reducers644 import independent,repeat_map

def enrich(r):
 # Report primitives:36 explicit lag-hit masks recover the scored lag counts.
 v=copy.deepcopy(r);v['gap_total']=r['O']+r['V'];pairs=[[j<r['lag_counts'][i] for i in range(64)] for j in range(36)];first=[0]*64;risk=[0]*64;runs=[]
 for p in pairs:
  start=next((i for i,b in enumerate(p) if b),len(p))
  for i in range(min(start+1,64)):risk[i]+=1
  if start<64:first[start]+=1
  runs.extend(len(list(g)) for yes,g in itertools.groupby(p) if yes)
 v['return_run_histogram']=dict(sorted(collections.Counter(str(x) for x in runs).items()));v['run13_count']=sum(x>=13 for x in runs)
 v.update(first_counts=first,risk_counts=risk,run13=any(x>=13 for x in runs),exact_mask=False,flatness=0,b=0,bc=0,component_histogram={str(k):n for k,n in collections.Counter(r['primitive_components']+[1]*(1027-r['R'])).items()},passage_histogram={'24':r['passages']})
 for f,val in TARGET.items():v[f+'_alone']=r[f]>=val
 return v

def run():
 clock('stage2_full_adapter_rehearsal_before');dest=G/'preblock_rehearsal';dest.mkdir(exist_ok=True);receipts=[]
 for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
  rr=[enrich(r) for r in primitive(case,ARMS[0])];[coherent(r) for r in rr];status=case if case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
  out=dest/case;out.mkdir(exist_ok=True);z,v=write_tables(json.loads(json.dumps(rr,sort_keys=True)),[ARMS[0]],out,status=status,instrument=True)
  assert load(out/'VERDICT.json')==v and (out/'VERDICT.md').read_text()==markdown(v)
  assert (out/'TABLES.md').read_text()==table(z) and (out/'EXTENDED.md').read_text()==extended(z)
  receipts.append(dict(branch=case,files=[pin(p) for p in sorted(out.iterdir())]))
 # Independent detector, floors, graph, lag, scalar and run consumers on physical synthetic packets.
 import random
 rng=random.Random(739070000);sx=[]
 for n in L:
  row=[]
  for t in range(n):
   a=rng.randrange(82)
   if row and a>=row[-1]:a+=1
   row.append(a)
  sx.append(row)
 h=slow_detect(sx);f=slow_floors(sx,h);real=C.structure_count(sx,h)
 for k in (*T.FLOORS,'triangle_failures'):assert f[k]==real[k],k
 assert tuple(graph(h)[k] for k in ('R','J','M'))==repeat_map(sx,h)
 from reducers644 import primary,compare
 a=primary(sx,h,C);b=independent(sx,h);compare(a,b)
 # Null validator is used exactly as in the real audit, with a valid primitive identity null.
 parent={'S':sx,'H':h};null={'S':sx,'null_receipt':{'P':list(range(83))}};S.null_verify(null,parent)
 # A physically changed opening with identical histogram must be rejected.
 altered=copy.deepcopy(null);altered['S'][0][0],altered['S'][0][1]=altered['S'][0][1],altered['S'][0][0]
 try:S.null_verify(altered,parent)
 except AssertionError:pass
 else:raise AssertionError('null opening validator')
 def wrong_null(q,p):return all(collections.Counter(x)==collections.Counter(y) for x,y in zip(q['S'],p['S']))
 assert wrong_null(altered,parent)
 # Seed replay regenerates native keys, tables, letter maps, decks and output bytes.
 node('native739.cjs',dest/'NATIVE_REPLAY.json');assert load(dest/'NATIVE_REPLAY.json')==load(G/'NATIVE.json')
 save('FULL_ADAPTER_REHEARSAL.json',dict(status='PASS',all_verdict_report_consumers=receipts,independent_floor_graph_lag_scalar_run_adapter=True,protected_null_validator=True,actual_faulty_null_consumer='histogram-only ignores protected openings',native_full_seed_regeneration=20,source_groups=0))
 c=load(D/'CONTROL_CHECKLIST.json');c['full_report_validation_receipt']='FULL_ADAPTER_REHEARSAL.json';save('CONTROL_CHECKLIST.json',c);seal('PRE_BLOCK_SEAL.json');clock('stage2_full_adapter_checkpoint')
if __name__=='__main__':run()
